# Claude runtime matrix (sibling of chatgpt-runtime-capability-matrix.md)

This replaces the ChatGPT runtime matrix for the Claude sibling skill. Read the
ChatGPT matrix only for the QA checks and palette rules it shares, which this
file does not repeat.

## Environment

- Work in `/home/claude/run-<uuid12>/`. Create `evidence/` inside it. This
  directory is local only and is not a deliverable location.
- Do not write deliverables to `/mnt/user-data/outputs` unless the requester
  asks for downloads. Do not call `present_files` for candidates.
- Shell access is `bash_tool`. Python is available through bash.
- Network from the sandbox is disabled. Source research uses `web_search` and
  `web_fetch`, which are separate tools, not sandbox network calls.

## Output canary

Run one isolated command: create the run directory and `evidence/`, write
`evidence/.canary` with fixed bytes, read it back, compare, and delete it. On any
failure, stop before source research and report `OUTPUT_STORAGE_BLOCKED` with the
exact error. Do not try other paths.

## Browser check

Look for a worker-installed Chromium in this order: the `CHROMIUM_PATH`
environment variable, then `which chromium chromium-browser google-chrome
google-chrome-stable chrome`. Verify the path is executable. Then check that
Python Playwright imports.

Launch only with the explicit path:
`p.chromium.launch(headless=True, executable_path=<path>)`. Never fall back to
Playwright's managed browser and never install a browser. Record the path and
`browser.version`. If anything is missing, mark browser checks BLOCKED and record
the exact discovery result. Do not report browser PASS.

## Transfer

Publication is covered in SKILL.md section 5: write locally, compute the Git blob
SHA-1, commit all files together, and verify each returned blob SHA against the
local value. Do not retry a failed transfer with another encoding. Do not split a
file to get it through.

## Checkpoint

Record `evidence/run-state.json` after each phase: job ID, lock ID, pinned
commit, file SHA-256 and byte counts, blob SHAs, the last verified phase, and the
exact error for any failure. The checkpoint is local only. It is never published.

## Stop codes

- `NO_ASSIGNMENT`: the assignment is absent or not `assigned`.
- `OUTPUT_STORAGE_BLOCKED`: the canary failed.
- `PUBLICATION_CAPABILITY_UNAVAILABLE`: a single-commit write or blob read-back
  cannot be proven before the lock.
- `LOCK_INTEGRITY_UNVERIFIABLE`: the complete private tree cannot be read before
  and after the lock change.
- `PUBLICATION_TRANSFER_FAILED`: a returned blob SHA does not match the local one,
  or the connector rejects the payload.
- `REFRESH_UNVERIFIED`: the pinned commit or a required file cannot be verified.

Each stop ends only the current run. It never pauses the recurring schedule.
