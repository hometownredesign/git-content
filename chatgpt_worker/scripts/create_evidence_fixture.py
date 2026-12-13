#!/usr/bin/env python3
"""Create an isolated, deterministic PARTIAL job fixture for the artifact workflow."""

from __future__ import annotations

import argparse
from datetime import datetime, timedelta, timezone
import hashlib
import json
from pathlib import Path
from uuid import NAMESPACE_URL, uuid5

SLOTS = {
    "forty": ("Forty", "candidate-forty.html"),
    "landed": ("Landed", "candidate-landed.html"),
    "story": ("Story", "candidate-story.html"),
}
DELIVERY_CHECKS = {
    "truthful_source_grounded_content",
    "core_contact_actions_safe",
    "no_unsafe_forms_or_file_upload",
    "standalone_html_document",
}


def write_json(path: Path, value: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def create_fixture(root: Path, run_id: str) -> tuple[str, str]:
    job_id = str(uuid5(NAMESPACE_URL, f"website-poc-evidence-fixture-job:{run_id}"))
    lock_id = str(uuid5(NAMESPACE_URL, f"website-poc-evidence-fixture-lock:{run_id}"))
    now = datetime.now(timezone.utc).replace(microsecond=0)
    slug = f"evidence-fixture-{run_id}"
    website = "https://fixture.example.test/"
    inbox = root / "private_automation/queue/generation/current-todo"
    jobs = root / "private_automation/queue/generation/jobs"
    write_json(inbox / "assignment.json", {
        "schema_version": 1, "status": "assigned", "job_id": job_id,
        "customer_key": slug, "assigned_at_utc": now.isoformat().replace("+00:00", "Z")
    })
    write_json(inbox / "in-progress.json", {
        "job_id": job_id, "lock_id": lock_id, "worker_id": "github-actions-evidence-fixture",
        "expires_at_utc": (now + timedelta(hours=2)).isoformat().replace("+00:00", "Z")
    })
    write_json(jobs / f"{job_id}.json", {
        "schema_version": 1, "job_id": job_id, "provider": "github-actions-fixture",
        "result_slug": slug, "row": {"website": website, "business": "Evidence Fixture", "category": "Test fixture"},
        "status": "assigned", "created_at_utc": now.isoformat().replace("+00:00", "Z"),
        "updated_at_utc": now.isoformat().replace("+00:00", "Z"), "result": None,
        "handoff": {"status": "not_ready", "content_post_batch_id": None, "handed_off_at_utc": None}
    })
    run_path = root / "results" / slug / f"run-{job_id}-lock-{lock_id}"
    run_path.mkdir(parents=True, exist_ok=True)
    candidates = []
    for slot, (template, filename) in SLOTS.items():
        payload = (
            f"<!doctype html><html lang='en'><head><meta charset='utf-8'><title>{template} fixture</title></head>"
            f"<body><main><h1>{template} fixture candidate</h1></main></body></html>"
        ).encode("utf-8")
        (run_path / filename).write_bytes(payload)
        candidates.append({
            "slot_id": slot, "template": template, "filename": filename,
            "delivery_status": "VERIFIED",
            "delivery_checks": [{"name": name, "status": "PASS", "finding": "Fixture delivery gate passed."}
                                for name in sorted(DELIVERY_CHECKS)],
            "status": "PARTIAL", "static_check_status": "PARTIAL",
            "failures": ["Visual review intentionally incomplete in fixture."],
            "static_errors": [],
            "quality_dimensions": {name: {"status": "PARTIAL", "evidence": "Fixture intentionally exercises PARTIAL."}
                                   for name in ("functional", "visual", "experience")},
            "byte_count": len(payload), "sha256": hashlib.sha256(payload).hexdigest(),
            "viewports": [{"name": "desktop", "status": "PASS", "errors": []},
                          {"name": "mobile", "status": "BLOCKED", "errors": ["Fixture intentionally omits browser QA."]}],
            "checks": [{"name": "exact_saved_bytes_and_static_requirements", "status": "PASS"},
                       {"name": "browser_viewport_and_interaction_matrix", "status": "BLOCKED"},
                       {"name": "rendered_template_credits_absent", "status": "PASS"}]
        })
    qa = {
        "schema_version": 1, "run_id": f"fixture-{run_id}",
        "created_at": now.isoformat().replace("+00:00", "Z"),
        "runtime_profile": "chatgpt_native", "finished_checks": True,
        "job_id": job_id, "lock_id": lock_id, "source_url": website,
        "delivery_status": "VERIFIED", "native_qa_status": "PARTIAL",
        "improvement_log": [{
            "candidate_slot": slot, "category": "browser_qa", "severity": "medium",
            "status": "BLOCKED", "check": "browser_viewport_and_interaction_matrix",
            "finding": "Fixture intentionally skips browser review.",
            "recommended_adjustment": "Run browser QA in a real worker assignment."
        } for slot in SLOTS],
        "candidate_results": candidates
    }
    write_json(run_path / "native-qa.json", qa)
    return job_id, lock_id


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--private-root", required=True, type=Path)
    parser.add_argument("--run-id", required=True)
    parser.add_argument("--github-output", required=True, type=Path)
    args = parser.parse_args()
    job_id, lock_id = create_fixture(args.private_root, args.run_id)
    with args.github_output.open("a", encoding="utf-8") as output:
        output.write(f"job_id={job_id}\nlock_id={lock_id}\n")
    print(json.dumps({"status": "fixture_created", "job_id": job_id, "lock_id": lock_id}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
