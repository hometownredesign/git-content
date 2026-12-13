#!/usr/bin/env python3
"""Assert that the disposable fixture job was completed from its artifact."""

from __future__ import annotations

import argparse
import json
from pathlib import Path


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--private-root", required=True, type=Path)
    parser.add_argument("--job-id", required=True)
    parser.add_argument("--lock-id", required=True)
    parser.add_argument("--artifact-id", required=True)
    args = parser.parse_args()
    path = args.private_root / "private_automation/queue/generation/jobs" / f"{args.job_id}.json"
    job = json.loads(path.read_text(encoding="utf-8"))
    result = job.get("result") if isinstance(job, dict) else None
    artifact = result.get("evidence_artifact") if isinstance(result, dict) else None
    checks = {
        "job_completed": job.get("status") == "completed",
        "lock_matches": isinstance(result, dict) and result.get("lock_id") == args.lock_id,
        "partial_delivery_preserved": isinstance(result, dict) and result.get("qa_status") == "PARTIAL",
        "delivery_verified": isinstance(result, dict) and result.get("delivery_status") == "VERIFIED",
        "artifact_provider": isinstance(artifact, dict) and artifact.get("provider") == "github_actions",
        "artifact_id_matches": isinstance(artifact, dict) and str(artifact.get("id")) == args.artifact_id,
        "artifact_retention": isinstance(artifact, dict) and artifact.get("retention_days") == 7,
        "handoff_blocked": isinstance(job.get("handoff"), dict) and job["handoff"].get("status") == "not_ready",
    }
    print(json.dumps({"status": "passed" if all(checks.values()) else "failed",
                      "job_id": args.job_id, "checks": checks}, sort_keys=True))
    return 0 if all(checks.values()) else 1


if __name__ == "__main__":
    raise SystemExit(main())
