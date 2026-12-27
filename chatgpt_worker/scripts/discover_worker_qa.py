#!/usr/bin/env python3
"""Find the worker QA report for the live in-progress lock."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys
from uuid import UUID

from chatgpt_worker.run_paths import resolve_run_path


def _path_state(path: Path) -> dict[str, object]:
    """Describe a path without following a symlink for its type classification."""
    try:
        is_symlink = path.is_symlink()
        return {
            "path": str(path),
            "exists": path.exists(),
            "is_symlink": is_symlink,
            "is_dir": False if is_symlink else path.is_dir(),
            "is_file": False if is_symlink else path.is_file(),
        }
    except OSError as error:
        return {"path": str(path), "inspection_error": str(error)}


def _emit_discovery_diagnostics(
    private_root: Path, private_commit: str, job_id: str, lock_id: str
) -> None:
    """Emit read-only checkout, filesystem, and Git-tree evidence on lookup failure."""
    results_root = private_root / "results"
    run_name = f"run-{job_id}-lock-{lock_id}"
    diagnostic: dict[str, object] = {
        "event": "worker_qa_run_directory_discovery_diagnostics",
        "supplied_private_commit": private_commit,
        "private_root": _path_state(private_root),
        "results_root": _path_state(results_root),
        "job_id": job_id,
        "lock_id": lock_id,
        "expected_run_directory_name": run_name,
        "filesystem_entries": [],
        "expected_run_paths": [],
        "git_head": None,
        "git_tree_results_entry_count": None,
        "git_tree_customer_directories": [],
        "git_tree_matching_run_paths": [],
        "git_tree_command_error": None,
    }

    head = subprocess.run(
        ["git", "-C", str(private_root), "rev-parse", "HEAD"],
        capture_output=True, text=True, timeout=20, check=False,
    )
    diagnostic["git_head"] = head.stdout.strip() if head.returncode == 0 else None
    if head.returncode != 0:
        diagnostic["git_tree_command_error"] = {
            "command": "git rev-parse HEAD",
            "returncode": head.returncode,
            "stderr": head.stderr.strip()[:2000],
        }

    entries: list[dict[str, object]] = []
    expected_paths: list[dict[str, object]] = []
    if results_root.is_dir() and not results_root.is_symlink():
        try:
            for child in sorted(results_root.iterdir(), key=lambda item: item.name):
                entries.append({
                    "name": child.name,
                    "is_symlink": child.is_symlink(),
                    "is_dir": False if child.is_symlink() else child.is_dir(),
                    "is_file": False if child.is_symlink() else child.is_file(),
                })
                expected_paths.append(_path_state(child / run_name))
        except OSError as error:
            diagnostic["filesystem_listing_error"] = str(error)
    diagnostic["filesystem_entries"] = entries
    diagnostic["expected_run_paths"] = expected_paths

    tree = subprocess.run(
        ["git", "-C", str(private_root), "ls-tree", "-r", "--name-only", "HEAD", "--", "results/"],
        capture_output=True, text=True, timeout=30, check=False,
    )
    if tree.returncode == 0:
        tracked_paths = [line for line in tree.stdout.splitlines() if line]
        diagnostic["git_tree_results_entry_count"] = len(tracked_paths)
        customer_dirs = sorted({
            parts[1] for item in tracked_paths
            if len(parts := item.split("/")) >= 3 and parts[0] == "results"
        })
        diagnostic["git_tree_customer_directories"] = customer_dirs
        diagnostic["git_tree_matching_run_paths"] = [
            item for item in tracked_paths
            if f"/{run_name}/" in f"/{item}/" or item.endswith(f"/{run_name}")
        ]
    else:
        diagnostic["git_tree_command_error"] = {
            "command": "git ls-tree -r --name-only HEAD -- results/",
            "returncode": tree.returncode,
            "stderr": tree.stderr.strip()[:2000],
        }

    print(
        "QA discovery filesystem diagnostics: "
        + json.dumps(diagnostic, sort_keys=True, separators=(",", ":")),
        file=sys.stderr,
        flush=True,
    )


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
    try:
        run_path = resolve_run_path(private_root, job_id, lock_id)
    except (OSError, ValueError):
        _emit_discovery_diagnostics(private_root, private_commit, job_id, lock_id)
        raise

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
