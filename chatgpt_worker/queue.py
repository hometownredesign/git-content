"""Pure queue records for the single in-progress-file worker protocol."""

from __future__ import annotations

from copy import deepcopy
from datetime import datetime, timedelta, timezone
import re
from typing import Any
from uuid import UUID, uuid4, uuid5, NAMESPACE_URL
from urllib.parse import urlsplit


LOCK_TTL = timedelta(minutes=90)
# Stable UUIDv5 identity namespace, not a repository URL or access target.
# Keep this historical owner string unchanged so restored jobs retain their IDs.
JOB_NAMESPACE = "https://github.com/hometownredesignsites/git-content-private/chatgpt-worker/"
FINAL_FILES = {"forty": "candidate-forty.html", "story": "candidate-story.html"}
VALID_CANDIDATE_SETS = {frozenset({"forty", "story"})}


def valid_candidate_slots(candidates: Any) -> bool:
    return isinstance(candidates, dict) and frozenset(candidates) in VALID_CANDIDATE_SETS


class QueueConflict(ValueError):
    """The requested queue transition conflicts with current state."""


def parse_time(value: str | datetime) -> datetime:
    parsed = value if isinstance(value, datetime) else datetime.fromisoformat(value.replace("Z", "+00:00"))
    if parsed.tzinfo is None:
        raise ValueError("Queue timestamps must include a timezone")
    return parsed.astimezone(timezone.utc)


def timestamp(value: datetime) -> str:
    return value.astimezone(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")


def normalized_website(value: Any) -> str:
    """Return a stable host identity for a business website."""
    if not isinstance(value, str) or not value.strip():
        return ""
    raw = value.strip()
    parsed = urlsplit(raw if "://" in raw else "//" + raw)
    host = (parsed.hostname or "").casefold().rstrip(".")
    if host.startswith("www."):
        host = host[4:]
    try:
        return host.encode("idna").decode("ascii")
    except UnicodeError:
        return ""


def customer_identity(job: dict[str, Any]) -> str:
    """Prefer normalized website identity; retain a legacy label fallback."""
    row = job.get("row") if isinstance(job.get("row"), dict) else {}
    website = normalized_website(row.get("website"))
    if website:
        return website
    label = row.get("business") or row.get("company") or row.get("name") or job.get("result_slug", "")
    normalized = re.sub(r"[^a-z0-9]+", "-", str(label).casefold()).strip("-")
    return normalized or str(job.get("result_slug", ""))


def stable_job_id(source_job_id: str) -> str:
    UUID(source_job_id)
    return str(uuid5(NAMESPACE_URL, JOB_NAMESPACE + source_job_id))


def reconcile_sources(source_jobs: list[dict[str, Any]], existing: dict[str, dict[str, Any]], now: datetime) -> tuple[dict[str, dict[str, Any]], dict[str, int]]:
    """Import opted-in jobs with website-level, retry-aware duplicate protection."""
    current = deepcopy(existing)
    created = ignored = 0
    completed_by_id = {job.get("job_id"): job for job in current.values()
                       if job.get("status") == "completed" and isinstance(job.get("job_id"), str)}
    ordered_sources = sorted(source_jobs, key=lambda item: str(item.get("job_id", "")))
    for source in ordered_sources:
        if source.get("provider") != "chatgpt-worker" or not isinstance(source.get("job_id"), str):
            ignored += 1
            continue
        job_id = stable_job_id(source["job_id"])
        if job_id in current:
            continue
        row, slug, batch_id = source.get("row"), source.get("result_slug"), source.get("batch_id")
        if (not isinstance(row, dict) or not row or any(not isinstance(v, str) for v in row.values())
                or not isinstance(slug, str) or not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", slug)):
            ignored += 1
            continue
        try:
            UUID(batch_id)
        except (ValueError, TypeError):
            ignored += 1
            continue
        retry_of = source.get("retry_of_job_id")
        retry_reason = source.get("requeue_reason")
        if retry_of is not None or retry_reason is not None:
            try:
                UUID(retry_of)
            except (ValueError, TypeError) as error:
                raise QueueConflict("A retry must name one completed predecessor job.") from error
            if not isinstance(retry_reason, str) or not retry_reason.strip():
                raise QueueConflict("A retry must include a non-empty reason.")
        identity = customer_identity({"row": row, "result_slug": slug})
        if not identity:
            raise QueueConflict("A queue intake record has no stable customer identity.")
        same_customer = [job for job in current.values() if customer_identity(job) == identity]
        if retry_of is not None:
            predecessor = completed_by_id.get(retry_of)
            if not predecessor or customer_identity(predecessor) != identity:
                raise QueueConflict("A retry must reference a completed predecessor for the same website.")
            prior_attempts = [job for job in same_customer if job.get("retry_of_job_id") == retry_of]
            if prior_attempts:
                if all(isinstance(job.get("requeue_reason"), str)
                       and job["requeue_reason"].strip() == retry_reason.strip() for job in prior_attempts):
                    continue
                raise QueueConflict("This completed predecessor already has a different retry intent recorded.")
            if any(job.get("status") in {"queued", "assigned"} for job in same_customer):
                raise QueueConflict(f"A queued or assigned generation already exists for website identity {identity}.")
            # Source records without a generation record are unreconciled intents.
            # Same predecessor + reason is a replay; a different intent is rejected.
            duplicate_source = None
            for pending in ordered_sources:
                if pending.get("job_id") == source.get("job_id") or pending.get("provider") != "chatgpt-worker":
                    continue
                pending_row = pending.get("row") if isinstance(pending.get("row"), dict) else {}
                pending_identity = customer_identity({"row": pending_row, "result_slug": pending.get("result_slug", "")})
                if pending_identity != identity:
                    continue
                try:
                    pending_id = stable_job_id(pending.get("job_id"))
                except (ValueError, TypeError):
                    continue
                if pending_id in current:
                    continue
                if pending.get("retry_of_job_id") == retry_of and pending.get("requeue_reason") == retry_reason:
                    if str(pending.get("job_id", "")) < str(source.get("job_id", "")):
                        duplicate_source = pending
                        break
                    continue
                raise QueueConflict(f"An unreconciled intake already exists for website identity {identity}.")
            if duplicate_source is not None:
                continue
        elif same_customer:
            raise QueueConflict(f"Website identity {identity} already has generation history; a new run must explicitly reference its completed predecessor.")

        stamp = timestamp(now)
        record = {
            "schema_version": 1, "job_id": job_id, "source_job_id": source["job_id"],
            "batch_id": batch_id, "provider": "chatgpt-worker", "result_slug": slug,
            "row": deepcopy(row), "status": "queued", "created_at_utc": stamp,
            "updated_at_utc": stamp, "result": None,
            "handoff": {"status": "not_ready", "content_post_batch_id": None, "handed_off_at_utc": None},
        }
        if retry_of is not None:
            record["retry_of_job_id"] = retry_of
            record["requeue_reason"] = retry_reason.strip()
        current[job_id] = record
        created += 1
    return current, {"created": created, "ignored": ignored, "total": len(current)}


def make_lock(job_id: str, customer_key: str, customer_name: str, worker_id: str, now: datetime,
              lock_id: str | None = None, worker_display_name: str | None = None,
              worker_email: str | None = None) -> dict[str, Any]:
    UUID(job_id)
    UUID(lock_id) if lock_id else None
    if not customer_key or not customer_name or not worker_id:
        raise ValueError("customer_key, customer_name, and worker_id are required")
    return {
        "schema_version": 1, "job_id": job_id, "customer_key": customer_key,
        "customer_name": customer_name,
        "worker_id": worker_id, "lock_id": lock_id or str(uuid4()),
        "worker_display_name": worker_display_name, "worker_email": worker_email,
        "started_at_utc": timestamp(now), "expires_at_utc": timestamp(now + LOCK_TTL),
    }


def complete(job: dict[str, Any], lock: dict[str, Any], now: datetime,
             result_record: dict[str, Any], *, allow_expired_lock: bool = False) -> dict[str, Any]:
    if job.get("job_id") != lock.get("job_id") or job.get("status") != "assigned":
        raise QueueConflict("Job is not the active assigned job")
    if not isinstance(result_record, dict):
        raise QueueConflict("Result record must be an object")
    if result_record.get("lock_id") != lock.get("lock_id"):
        raise QueueConflict("Result does not match the current lock ID")
    if not allow_expired_lock and parse_time(lock.get("expires_at_utc")) <= now:
        raise QueueConflict("In-progress lock has expired")
    if result_record.get("qa_status") not in {"PASS", "PARTIAL"}:
        raise QueueConflict("Only a verified PASS or PARTIAL delivery can finish a generation job")
    if result_record.get("delivery_status") != "VERIFIED":
        raise QueueConflict("Candidate delivery integrity has not been verified")
    qa_status = result_record["qa_status"]
    candidates = result_record.get("candidates")
    if not valid_candidate_slots(candidates):
        raise QueueConflict("Result must contain exactly Forty and Story")
    for slot, candidate in candidates.items():
        filename = FINAL_FILES[slot]
        if (not isinstance(candidate, dict) or candidate.get("filename") != filename
                or candidate.get("delivery_status") != "VERIFIED"
                or candidate.get("qa_status") not in {"PASS", "PARTIAL"}):
            raise QueueConflict(f"Candidate {slot} is missing verified delivery metadata")
        if qa_status == "PASS" and candidate.get("qa_status") != "PASS":
            raise QueueConflict(f"Candidate {slot} did not pass required quality QA")
        size, digest = candidate.get("bytes"), candidate.get("sha256")
        if (isinstance(size, bool) or not isinstance(size, int) or size <= 0
                or not isinstance(digest, str) or not re.fullmatch(r"[a-f0-9]{64}", digest)):
            raise QueueConflict(f"Candidate {slot} has no verified byte count and SHA-256")
    updated = deepcopy(job)
    updated["result"] = deepcopy(result_record)
    updated["status"] = "completed"
    updated["updated_at_utc"] = timestamp(now)
    # PARTIAL remains visibly PARTIAL, but verified delivery may enter content-post.
    updated.setdefault("handoff", {})["status"] = "pending"
    return updated


def reserve_handoff(job: dict[str, Any], batch_id: str, now: datetime) -> dict[str, Any]:
    result_data = job.get("result")
    if (job.get("status") != "completed" or not isinstance(result_data, dict)
            or result_data.get("qa_status") not in {"PASS", "PARTIAL"}):
        raise QueueConflict("Only a completed PASS or PARTIAL job can enter content-post handoff")
    if not re.fullmatch(r"[0-9]+-[0-9]+", batch_id):
        raise ValueError("Content-post batch IDs must match the existing numeric-numeric format")
    result = deepcopy(job)
    handoff = result.setdefault("handoff", {})
    current_id = handoff.get("content_post_batch_id")
    if current_id:
        if current_id != batch_id or handoff.get("status") not in {"pending", "handed_off"}:
            raise QueueConflict("A different content-post batch ID is already reserved")
        return result
    if handoff.get("status") not in {"pending", "not_ready"}:
        raise QueueConflict("Only a pending or previously gated handoff can reserve a content-post batch")
    handoff.update({"content_post_batch_id": batch_id, "reserved_at_utc": timestamp(now), "status": "pending"})
    result["updated_at_utc"] = timestamp(now)
    return result


def mark_handed_off(job: dict[str, Any], batch_id: str, now: datetime) -> dict[str, Any]:
    result_data = job.get("result")
    if not isinstance(result_data, dict) or result_data.get("qa_status") not in {"PASS", "PARTIAL"}:
        raise QueueConflict("Only a completed PASS or PARTIAL job can be marked handed off")
    if job.get("status") != "completed" or job.get("handoff", {}).get("content_post_batch_id") != batch_id:
        raise QueueConflict("Completed job or reserved batch does not match handoff")
    if job["handoff"].get("status") == "handed_off":
        return deepcopy(job)
    if job["handoff"].get("status") != "pending":
        raise QueueConflict("Job handoff is not pending")
    result = deepcopy(job)
    result["handoff"].update({"status": "handed_off", "handed_off_at_utc": timestamp(now)})
    result["updated_at_utc"] = timestamp(now)
    return result
