# Antigravity runtime matrix (sibling of chatgpt-runtime-capability-matrix.md)

This replaces the ChatGPT runtime capability matrix for the Antigravity sibling
skill. Read `skills/website-poc-generator/references/chatgpt-runtime-capability-matrix.md`
only for the shared QA checks, viewport matrix, and palette/contrast rules that
this file does not repeat.

## Environment

- **OS & User:** Remote Linux VM (Ubuntu 24.04), non-root user `antigravity`
  (`HOME=/home/antigravity`).
- **Pre-cloned repositories:**
  - Public: `/home/antigravity/hometownredesign/git-content` (`chatgpt-worker`)
  - Private: `/home/antigravity/hometownredesign/git-content-private` (`chatgpt-worker`)
- **Local run directory:** Use a fresh isolated directory per run under
  `/home/antigravity/.gemini/jetski/brain/<conversation-id>/scratch/run-<uuid12>/`
  with an `evidence/` subdirectory (local only; never published). Screenshots
  and `evidence/run-state.json` remain local only.
- **Shell & Python:** `run_command` executes `bash` directly. Python 3.12 is
  installed (`python3`).
- **Web research tools:** `google_search` and `google:browse` run outside the
  VM sandbox. For public JS-rendered pages that require a live browser DOM, use
  the `browser` subagent (unauthenticated public pages only; stop on login
  walls, CAPTCHAs, or payment gates).
- **GitHub access:** The pre-configured `gh` CLI launcher at
  `/opt/antigravity/bin/gh` and git credential helper handle authentication for
  connected repositories. Never print, copy, or expose token files under
  `/opt/antigravity/tokens`.

## Output canary

Run one isolated command before source research: create the run directory and
`evidence/`, write `evidence/.canary` with fixed bytes, read it back, compare
byte-for-byte, and delete it. On any failure, stop and report
`OUTPUT_STORAGE_BLOCKED` with the exact error.

## Browser check

Resolve the Chromium executable in this order and stop at the first executable
match:

1. The `CHROMIUM_PATH` environment variable.
2. `PLAYWRIGHT_BROWSERS_PATH` (currently `/opt/ms-playwright`), accepting only a
   `chrome-headless-shell` or `chrome` binary inside a
   `chromium_headless_shell-*` or `chromium-*` directory. Resolve symlinks and
   record the real path.
3. `which chromium chromium-browser google-chrome google-chrome-stable chrome`.

Then verify Python Playwright imports:

```bash
python3 -c "import playwright; print(playwright.__file__)"
```

Launch only with the explicit resolved path:
`p.chromium.launch(headless=True, executable_path=<path>)`. Do not rely on
Playwright's implicit lookup or install a browser during a run. Record the
resolved path, `browser.version`, and discovery step in `evidence/run-state.json`
and the `native-qa.json` `browser` object. If no executable is found or the
import fails, mark browser checks `BLOCKED` (do not report browser `PASS`).

Known working paths in the Antigravity VM (verified 2026-12-28):

- Playwright headless shell:
  `/opt/ms-playwright/chromium_headless_shell-1255/chrome-headless-shell-linux64/chrome-headless-shell`
  (`Google Chrome for Testing 159.0.8154.6`)
- Playwright full Chromium:
  `/opt/ms-playwright/chromium-1255/chrome-linux64/chrome`
- System Google Chrome:
  `/usr/bin/google-chrome-stable` (`Google Chrome 158.0.8127.36`)
- Python: `Python 3.12.16` with `playwright` at
  `/opt/pyenv/versions/3.12.16/lib/python3.12/site-packages/playwright/__init__.py`

These paths are recorded as reference only; verify them live on every run.

## Transfer and publication

Covered in `SKILL.md` section 5:

1. Write bytes locally and compute byte count, SHA-256, and Git blob SHA-1
   (`git hash-object`).
2. Stage and commit `candidate-forty.html`, `candidate-story.html`, and
   `native-qa.json` together in a single commit on `chatgpt-worker`.
3. Revalidate live assignment and lock on `origin/chatgpt-worker`.
4. Non-forced `git push origin chatgpt-worker`.
5. Independently read back all three files from remote (`gh api` or fresh
   `git fetch` + `git show origin/chatgpt-worker:<path>`) and verify blob SHAs,
   byte counts, SHA-256, and parsed JSON semantic equality.

No Base64 relay or Files staging bridge is used.

## `runtime_profile` compatibility

The post-nonce Actions validator
(`chatgpt_worker/scripts/build_evidence_artifact.py`) currently allowlists only:

- `chatgpt_native`
- `browser_github_limited`

Do **not** emit `antigravity_native`, `full_parity`, or any QA grade in
`native-qa.json`'s `runtime_profile` field until that allowlist is updated. Use
`chatgpt_native` when full local Chromium QA executes (or
`browser_github_limited` when browser checks are unavailable), and record the
actual Antigravity runtime and browser path/version separately in the `browser`
object and terminal run report.

## Checkpoint

Maintain `evidence/run-state.json` locally after each phase:

- `job_id`, `lock_id`, `customer_key`
- pinned public and private commit SHAs and root tree SHAs
- per-file byte counts, SHA-256, and Git blob SHAs
- resolved Chromium path, version, and Playwright discovery step
- last verified phase and exact error/next recovery action for any failure

`evidence/run-state.json` and screenshots are local only and are never
committed or published.

## Stop codes

- `NO_ASSIGNMENT`: `current-todo/assignment.json` is absent or not `assigned`.
- `OUTPUT_STORAGE_BLOCKED`: the local output canary failed.
- `PUBLICATION_CAPABILITY_UNAVAILABLE`: `gh`/`git` push or read-back capability
  cannot be verified before taking the lock.
- `LOCK_INTEGRITY_UNVERIFIABLE`: the complete private tree cannot be inspected
  before and after a lock commit.
- `PUBLICATION_TRANSFER_FAILED`: a remote read-back blob SHA, byte count, or
  digest does not match local bytes, or the non-forced push fails.
- `REFRESH_UNVERIFIED`: a pinned commit or required file/tree SHA cannot be
  verified against the remote branch head.
- `IMAGE_SET_INCOMPLETE`: usable verified photos cannot meet the six-image
  contract after source-site extraction and stock fallback.

Browser absence is not a stop code. It marks browser checks `BLOCKED` and the
run may still finish as `PARTIAL` when every delivery-safety and mandatory
image-set check passes.

Each stop ends only the current run. It never pauses or modifies any recurring
schedule.
