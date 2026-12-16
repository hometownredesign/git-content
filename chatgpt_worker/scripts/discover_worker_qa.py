#!/usr/bin/env python3
"""Find the worker QA report for the live in-progress lock."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
import re
import sys
from uuid import UUID


def discover(private_root: Path, private_commit: str) -> dict[str, list[dict[str, object]]]:
    inbox = private_root / "private_automation/queue/generation/current-todo"
    try:
        assignment = json.loads((inbox / "assignment.json").read_text(encoding="utf-8"))
        lock = json.loads((inbox / "in-progress.json").read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return {"include": []}
    job_id, lock_id = assignment.get("job_id"), lock.get("lock_id")
    if (assignment.get("status") != "assigned" or lock.get("job_id") != job_id
            or not isinstance(job_id, str) or not isinstance(lock_id, str)):
        return {"include": []}
    try:
        UUID(job_id)
        UUID(lock_id)
    except (ValueError, TypeError):
        return {"include": []}
    job_path = private_root / "private_automation/queue/generation/jobs" / f"{job_id}.json"
    try:
        job = json.loads(job_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return {"include": []}
    if not isinstance(job, dict) or job.get("job_id") != job_id or job.get("status") != "assigned":
        return {"include": []}
    slug = job.get("result_slug")
    if not isinstance(slug, str) or not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", slug):
        return {"include": []}
    results_root = private_root / "results"
    run_name = f"run-{job_id}-lock-{lock_id}"
    preferred_run = results_root / slug / run_name

    # Older worker jobs may have a customer-key directory that differs from
    # the queue's result_slug. Resolve by the immutable job+lock directory
    # name, never by a fuzzy customer-name match.
    if preferred_run.is_dir() and not preferred_run.is_symlink():
        run_path = preferred_run
    else:
        matches = []
        if results_root.is_dir() and not results_root.is_symlink():
            for customer_dir in results_root.iterdir():
                if customer_dir.is_symlink() or not customer_dir.is_dir():
                    continue
                candidate = customer_dir / run_name
                if candidate.is_dir() and not candidate.is_symlink():
                    matches.append(candidate)
        if len(matches) != 1:
            return {"include": []}
        run_path = matches[0]

    qa_path = run_path / "native-qa.json"
    if qa_path.is_symlink() or not qa_path.is_file():
        return {"include": []}
    return {"include": [{
        "protocol": "worker-qa",
        "job_id": job_id,
        "lock_id": lock_id,
        "worker_id": lock.get("worker_id", ""),
        "qa_sha256": hashlib.sha256(qa_path.read_bytes()).hexdigest(),
        "run_path": run_path.relative_to(private_root).as_posix(),
        "private_commit": private_commit,
    }]}


def main() -> int:
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--private-root", required=True, type=Path)
    parser.add_argument("--private-commit", required=True)
    parser.add_argument("--github-output", required=True, type=Path)
    args = parser.parse_args()
    try:
        matrix = discover(args.private_root, args.private_commit)
        encoded = json.dumps(matrix, separators=(",", ":"))
        with args.github_output.open("a", encoding="utf-8", newline="\n") as output:
            output.write(f"matrix={encoded}\n")
            output.write(f"has_work={'true' if matrix['include'] else 'false'}\n")
    except (OSError, ValueError, TypeError) as error:
        print(f"QA discovery failed: {error}", file=sys.stderr)
        return 1
    print(f"Discovered {len(matrix['include'])} live QA report(s).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
