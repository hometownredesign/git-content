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
- Sandbox network is restricted by the platform. Source research uses `web_search`
  and `web_fetch`, which are separate tools, not sandbox network calls. Package
  managers may be reachable when the platform allows them; that does not change
  any rule in this file.

## Output canary

Run one isolated command: create the run directory and `evidence/`, write
`evidence/.canary` with fixed bytes, read it back, compare, and delete it. On any
failure, stop before source research and report `OUTPUT_STORAGE_BLOCKED` with the
exact error. Do not try other paths.

## Browser check

Resolve the browser executable in this order and stop at the first that is
executable:

1. The `CHROMIUM_PATH` environment variable.
2. `which chromium chromium-browser google-chrome google-chrome-stable chrome`.
3. The configured Playwright browser cache, `${PLAYWRIGHT_BROWSERS_PATH}`
   (currently `/opt/pw-browsers`). Accept only a `chrome-headless-shell` or
   `chrome` binary inside a `chromium_headless_shell-*` or `chromium-*`
   directory. Resolve symlinks and record the real path.

Then check that Python Playwright imports.

Launch only with that explicit path:
`p.chromium.launch(headless=True, executable_path=<path>)`. Do not use
Playwright's implicit browser lookup. Do not install a browser as part of a run.
A browser installed by the owner through the platform is acceptable. Record the
resolved path, `browser.version`, and the discovery step that found it. If no
step finds an executable or the import fails, mark browser checks BLOCKED and
record the exact discovery result. Do not report browser PASS.

Known working path in the current sandbox (verified 2026-12-28):
`/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell`,
version 159.0.8154.112. Set `CHROMIUM_PATH` to it, or let step 3 find it. The
path is not guaranteed in a scheduled run's environment; the check runs every time.

## Transfer

Publication is covered in SKILL.md section 5: write locally, compute the Git blob
SHA-1, commit all files together, and verify each returned blob SHA against the
local value. Do not retry a failed transfer with another encoding. Do not split a
file to get it through.

## Checkpoint

Record `evidence/run-state.json` after each phase: job ID, lock ID, pinned
commit, file SHA-256 and byte counts, blob SHAs, browser path and version, the
last verified phase, and the exact error for any failure. The checkpoint is local
only. It is never published.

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

Browser absence is not a stop code. It marks browser checks BLOCKED and the run
may still finish as PARTIAL when every delivery-safety check passes.

Each stop ends only the current run. It never pauses the recurring schedule.
