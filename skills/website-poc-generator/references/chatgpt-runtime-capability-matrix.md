# ChatGPT-native runtime and QA

The worker's generation, QA, and QA-report creation run in the active ChatGPT session. The worker publishes native-qa.json together with the three final candidate HTML files; the existing post-nonce GitHub validator independently certifies all four committed files. Do not retrieve or reconstruct GitHub runner chunks, transfer repository scripts into Python Run, invoke the separate official 27-check suite, or depend on an unsupported cross-runtime handoff.

## One-time session preflight

Before generation, check only the capabilities this run needs:

1. Can this session save the three HTML files and local QA artifacts to a downloadable output location? The first Python cell must be an isolated output preflight only; do not combine directory creation with imports or candidate-generation logic that could continue after a failure. Check the established downloadable root, create a fresh run-specific child directory and its `evidence/` subdirectory inside `try`, then create, read back, compare, and delete a canary file inside `evidence/`. Catch `OSError`/`PermissionError` from both `mkdir` and canary operations and print the blocked status to the chat; never try to write an error JSON into the denied directory. Do not reuse earlier run folders or try multiple sibling paths when the same root is denied. Use another path only if the runtime documents it as downloadable; never assume `/tmp` or the working directory is downloadable. Do not generate candidates or make production writes unless this check passes. A tool-service rate limit that prevents the cell from running is not an output-storage failure. While waiting for a momentary rate-limit retry, read-only source research and planning may proceed, but no candidate may be generated/saved and no production lock or repository state may be written. If the cell ran and found the filesystem unavailable, stop before source research and candidate generation.

Use this shape, substituting only the runtime's documented downloadable root:

```python
from pathlib import Path
from uuid import uuid4

download_root = Path(DOCUMENTED_DOWNLOAD_ROOT)
run_dir = download_root / f"website-poc-{uuid4().hex[:12]}"
evidence_dir = run_dir / "evidence"
try:
    if not download_root.is_dir():
        raise OSError(f"Download root is unavailable: {download_root}")
    evidence_dir.mkdir(parents=True, exist_ok=False)
    canary = evidence_dir / ".write-canary"
    canary.write_bytes(b"website-poc-output-preflight")
    if canary.read_bytes() != b"website-poc-output-preflight":
        raise OSError("Output canary read-back mismatch")
    canary.unlink()
except OSError as exc:
    output_storage_ok = False
    print({"output_storage": "BLOCKED", "path": str(evidence_dir),
           "error_type": type(exc).__name__, "error": str(exc)})
else:
    output_storage_ok = True
    print({"output_storage": "PASS", "path": str(run_dir)})
```

Do not execute the source-research or generation cells unless `output_storage_ok` is `True`.
2. Is Python Run available, and can it read the exact saved bytes and calculate SHA-256?
3. Is Playwright importable, and can it drive the worker's native Chromium executable? Playwright is the automation client; its managed browser download is not the browser for this worker. Locate only a browser installed in the worker environment, preferring an explicitly configured `CHROMIUM_PATH`, then `shutil.which()` for `chromium`, `chromium-browser`, `google-chrome`, `google-chrome-stable`, or `chrome`, then the platform's standard system-browser locations. Resolve the path, verify it exists and is executable, and reject paths inside a Playwright package or browser cache. Launch only that exact path with async Playwright, for example `await p.chromium.launch(headless=True, executable_path=native_chromium_path)`. Never call `p.chromium.launch()` without `executable_path`, and never fall back to Playwright's managed browser. Do not install or download a browser. Read `browser.version` and smoke-test with `page.set_content()`; do not use local HTTP navigation for this check. Record the resolved executable path and browser version. If no worker-installed executable is found or it fails to launch, record the discovery result and exact launch error, continue all independent static and delivery-safety checks, and mark browser-dependent checks BLOCKED. When local browser checks are unavailable, record those local checks as BLOCKED and continue candidate delivery if all delivery-safety gates pass. Do not report local browser PASS or overall QA PASS when browser-dependent checks are blocked. Record the actual local browser capability and check outcomes in native-qa.json.
4. Can the selected Chromium accept the exact HTML using `page.set_content()`, set 1440×900 and 390×844 viewports for the full check set, measure contact layout at 768×900, and save local QA screenshots? Screenshots remain local-only; the worker never uploads them.
5. Can this exact worker invocation complete the Base64 Files-to-GitHub
   publication route? Inspect the actual tool inventory and full schemas.
   Confirm `create_blob` accepts repository, string content, and
   `encoding: "base64"`. The currently verified `fetch_blob` connector returns
   decoded UTF-8 text in its `content` field and exposes no separate encoding
   field; re-encode that returned string as UTF-8 bytes for exact byte
   comparison. If the live schema/behavior differs, inspect the actual
   response and prove a byte-preserving decode path before proceeding. The evidence contract
   defines the Python raw-bytes → unwrapped Base64 text file → Files upload/read
   → exact Base64 text comparison → GitHub Base64 blob → decoded byte
   comparison. Record observed tool names, required/optional arguments,
   supported encodings, response encoding, blob read-back route, and test
   results in `evidence/run-state.json` under `publication_capability`;
   carry the relevant sanitized observation into `native-qa.json`
   `run_state_snapshot`. Never include credentials, tokens, headers, or
   unrelated account data. Do not infer capability from a prior invocation or
   mere GitHub connectivity. The complete isolated test must pass before lock
   acquisition, including HTML and JSON fixtures with and without terminal
   newlines, non-ASCII UTF-8, exact Base64 transfer, decoded byte
   count/SHA-256/equality, and JSON duplicate-key-safe semantic equality.
   Temporary Library cleanup is best-effort only: record deletion errors or
   unconfirmed cleanup separately, but never make them a pre-lock or
   publication blocker. Tool inventory alone does not prove the route. If
   schema inspection or any byte/JSON round-trip verification fails, record
   the exact limitation and stop before production lock acquisition.

Use the active notebook event loop correctly: `await main()` when it is already running; do not call `asyncio.run()` in a running loop. Prefer `async with async_playwright() as p:` so the Playwright manager is cleaned up by its context manager. Close the browser in a `finally` block, but do not additionally call `p.stop()` from that pattern. Read `browser.version` as the documented string property, without calling or awaiting it. Do not wait for network idle. Record observed worker-runtime capabilities once in the local `evidence/run-state.json`; the worker records its observed runtime/browser capabilities in `native-qa.json`.

### Transient Python/analysis-service recovery

Distinguish a tool-service failure from a completed capability check. Messages such as `Analysis Errored`, an unavailable Python/data-analysis service, or a cell cancellation before it returns a result mean the check has **no result**; they do not prove Python or Chromium is unavailable and are not candidate failures. A previous invocation's error is never the current invocation's capability result: each fresh worker invocation must make its own one-cell runtime/output preflight after it sees an assigned job and before it acquires or replaces the global lock. Do not inherit a prior worker's `BLOCKED` label as a current check result.

A generic message such as “I can't do more advanced data analysis right now” is not by itself an account quota, an actual GitHub publication failure, or a reason to wait for a new user request. Apply the bounded recovery below during the same worker invocation. Do not abandon completed local work or report a publication blocker before attempting the prescribed fresh minimal probe, unless the runtime explicitly reports a quota/reset window or prevents any further tool call. If the probe remains unavailable, mark only the Python-dependent operation `INTERRUPTED` or `BLOCKED` as appropriate, record the exact service message and attempts, preserve the same run directory and lock state, and continue any safe independent work. Do not route around an explicit quota by switching workers or executors.

For a momentary tool rate limit (for example, an explicit `429` or brief “try again” response without an account-quota/reset notice), do not end the invocation immediately. Keep the failed cell unchanged and do not replay it. While waiting for its stated retry interval—or 30 seconds when no interval is given—continue only independent read-only preparation: reread the current assignment and lock, fetch current skill references, research the assigned business using available read-only sources, and prepare a source-fact/design plan in working context. Do not generate or save candidates, acquire/replace a lock, or write GitHub state while output preflight is unconfirmed. Then run a fresh minimal cell that performs only the output canary. If the first retry is still explicitly momentary-rate-limited, do one final retry after the stated interval (or a further 30 seconds); cap at three total preflight attempts. When it passes, immediately reread assignment and lock, acquire/resume only if still eligible, create the fresh run directory and checkpoint, and continue using the read-only preparation. If state changed, discard that preparation and follow the new live assignment. If a preflight cell actually runs and reports a filesystem permission/storage error, do not keep retrying paths; stop artifact-dependent work.

Run directories and notebook files are local to the runtime that created them; they are not automatically shared across chats, accounts, workers, or fresh Python environments. Resume a prior run only when the current invocation can access and verify its exact directory and checkpoint. Never report historical paths, hashes, or checkpoint statuses as evidence for a new runtime.

For an interrupted **production** run whose local directory is unavailable, do not stop solely because that path is missing. Reread the live assignment, job record, global `in-progress.json` lock, results path, evidence path, and public signal. Resume an unexpired lock only when its job and lock IDs match the saved checkpoint and account ownership is verified. If the lock is expired but the inbox and job record still identify that same job as `assigned`, acquire it by atomically replacing it with a fresh lock ID; never reuse the expired ID. A new chat/account may do this without the old local checkpoint, but must create a fresh local run state. The non-forced update determines the winner; after a conflict, reread and proceed only if the live lock matches this invocation. Workers never change job status or delete the lock.

Recovery follows these publication stages in order. First inspect the live assignment, job result, current lock, private results path, and public signal.

1. **Local work incomplete:** resume from verified local files and checkpoints where accessible. Revalidate the live assignment and lock before production writes.
2. **Four-file publication incomplete:** publish the three final candidate HTML files and worker-generated native-qa.json together in one tree/commit. Preserve successful blob IDs and resume from the last verified Git object.
3. **Four-file commit present; read-back pending:** retrieve all four committed files read-only and verify exact bytes, byte counts, SHA-256, Git blob IDs, report schema, job/lock identity, candidate references, and improvement-log completeness. Do not send the nonce until every check passes.
4. **Four files verified; nonce absent:** revalidate the live assignment/lock and public signal. If the matching signal is absent, send the nonce once.
5. **Nonce present; validator/verifier pending:** do not send another nonce. The existing post-nonce validator independently certifies the four committed files, publishes the manifest/evidence package, and hands off to the verifier. Use bounded read-only job-record checks; do not create the manifest or mutate queue state.

If private publication cannot be completed, local files may be returned as a local-only PARTIAL artifact, but the queue job is not delivered or completed and no nonce is sent. A queue PARTIAL delivery requires all three candidates and native-qa.json to be committed together and byte-verified. Visual, experience, browser, and other non-safety quality findings may remain PARTIAL when delivery-safety checks pass. Invalid ownership, unsafe candidate content, missing files, invalid report metadata, or exact-byte mismatch blocks nonce delivery. Never regenerate or overwrite a finalized candidate set merely because the later validator or verifier stage failed.

- Keep Python work in short, phase-specific cells. After a transient service error, do not replay the failed large cell. Make at most one bounded recovery attempt with a fresh, minimal Python cell when the tool is available again. The probe should only confirm execution and basic filesystem access to the already-approved run directory; do not rerun source research, regenerate successful candidates, repeat the output-storage canary, or repeat a capability probe that completed successfully. A fresh production invocation is different from an in-run retry: it performs its own single current preflight and does not rely on the prior invocation's error or retry count.
- Classify explicit account usage caps separately from transient service errors. If the service says the account has reached a quota and names or implies a reset window, do not retry Python during that window and do not route the work through another worker or executor to bypass the cap. Because the runtime/output gate has not passed, do not acquire or replace a lock and make no production writes. Leave the assigned job and any existing lock untouched. Report the actual quota message and queue state; the normal scheduled workflow will encounter the still-available assignment after capabilities return. Do not call a failed momentary service rate limit a quota cap unless the service actually reports a cap/reset window.
- When the exact directory is still accessible in the same runtime, reuse the same run ID and output directory; never create a second directory solely because the notebook kernel or service recovered. If the kernel reset, re-import dependencies and reconstruct state from saved files; do not assume notebook variables survived. If the directory is missing or unreadable, do not silently substitute another path under the old run ID: follow the production-restart rule above or stop before production writes when its conditions are not met.
- Maintain `evidence/run-state.json` as a mutable local-only checkpoint, updating it after each completed phase and candidate write/advisory-QA unit. Do not upload it. All screenshots and other per-viewport artifacts are local QA materials only; the worker publication set is the three candidate HTML files plus native-qa.json. The worker creates the report and its `run_state_snapshot`. Record job/lock IDs, last completed phase, candidate hashes/publication state, each check unit and status, and any exact error plus next recovery action. A checkpoint never turns an interrupted or unrun check into PASS.
- Once Python is available, verify the checkpoint and re-hash saved candidates and any retained local screenshots before resuming. Resume the first incomplete phase and only the interrupted or digest-invalid QA units; keep completed, digest-matched evidence. Do not repeat source research, regenerate a candidate, or rerun a completed viewport check unless its input digest changed or the saved result is missing/invalid.
- If the one recovery probe also fails or the service remains unavailable, stop only the Python-dependent work that cannot proceed. Continue every remaining task supported by the available tools, including source notes, GitHub reads/writes already authorized, organizing already-saved local outputs, and reporting. Deliver every existing verified file; do not claim a missing or unverified artifact. Report the exact last completed phase, the same run directory, complete versus interrupted artifacts/checks, and the next resumable phase. Do not loop retries or use another executor to bypass an explicit account cap. A completed check that actually reports Python/Playwright/Chromium unavailable follows the normal degraded-capability rules below, not this transient-recovery path.

A missing optional local archive helper does not block four-file candidate and QA publication. Use the four-file transfer rules in [the evidence contract](evidence-contracts.md). If Python/data-analysis is unavailable, use the bounded runtime recovery above; do not classify an unattempted candidate upload as a GitHub failure.

For resilience to cell timeouts, separate generation, static validation, and browser QA into bounded batches. Generate and save one candidate at a time, then verify its saved bytes before proceeding. Prefer one candidate and one viewport/check group per cell; never combine all candidates, all viewports, and repairs into one long cell. Save each check result and any local screenshot immediately and checkpoint before the next unit. The worker does not assemble or publish the evidence package. Use `try/finally` for browser closure and checkpoint only after the associated output has been verified. A failure in one unit must not discard results already saved for other candidates or viewports.

### GitHub publication recovery

The worker publishes four files in one lock-scoped candidate checkpoint: candidate-forty.html, candidate-landed.html, candidate-story.html, and native-qa.json. The report is generated locally from the exact final candidate bytes and QA actually performed.

Before production lock acquisition, inspect the actual GitHub publication tool inventory and complete schemas. Prove the isolated Python raw-bytes → unwrapped Base64 text → Files upload/read → exact Base64 text comparison → `create_blob(encoding:"base64")` → `fetch_blob` decode/read-back route with four fixtures: HTML and JSON with and without terminal newlines, including non-ASCII UTF-8. Record original byte counts/SHA-256, exact Base64 equality, returned blob SHAs, response encoding, decoded byte equality/count/hash, and duplicate-key-safe JSON semantic comparison. Temporary Library cleanup is best-effort housekeeping: record its result separately, but do not include it in the capability pass/fail decision. The detailed procedure is in [the evidence contract](evidence-contracts.md). Tool inventory alone is not proof. Confirm the route can create multiple blobs, one tree, one commit, and a non-forced branch-ref update. Record observed schemas, arguments, encoding contract, read-back route, and results in the local checkpoint. Do not infer capability from a prior invocation, invent missing arguments, or silently omit required parameters. A failed fixture or unverified response encoding is a hard stop before acquiring or replacing the production lock; cleanup errors are not.

For each of the four final files, compute raw byte count and SHA-256, Base64-encode the exact saved bytes without line wrapping or a terminal newline, transfer the Base64 text through Files, and require exact text equality after retrieval. Create the blob with `encoding:"base64"`; fetch it, decode according to the actual response contract, and require exact original-byte equality, byte count, SHA-256, and Git blob identity. For native-qa.json also require duplicate-key-safe parsing and semantic equality with the locally validated report, including schema, job/lock identity, candidate references, and improvement-log completeness. Commit all four in one tree/commit. After updating the branch, read back all four files and independently repeat the decoded-byte and JSON checks. The worker sends the nonce only after all four files pass and the live assignment/lock remains current.

If blob creation, tree creation, commit creation, ref update, or read-back fails, classify the actual failing stage and preserve all successful Git object IDs. Resume from the last verified object; do not regenerate verified candidates or publish the report separately. A local call-construction error is not a GitHub API rejection. Use one bounded corrected attempt only when the actual exception identifies a correctable argument/construction issue; do not repeat an unchanged failed call.

The existing post-nonce validator independently checks the worker QA report and three candidate files from the private results commit. It verifies the report byte count and SHA-256, candidate byte counts and SHA-256 against report metadata, HTML5 structure, report schema, delivery-safety attestations, and improvement-log completeness, then continues its existing manifest/evidence-package publication and verifier handoff. The worker verifies Git blob IDs and exact read-back before nonce delivery. Do not create a separate pre-nonce QA finalizer, polling workflow, or continuation worker.

## Known Wix image limitation

This ChatGPT runtime has previously discovered Wix image URLs but failed to display or load their pixels through the tested image-open and Chromium paths. Follow [image policy](image-policy.md): do not repeat thumbnail, DNS, HTTP, APIRequestContext, or Chromium image probes for the same runtime profile unless capabilities materially change or the user asks for a diagnostic. Do not ask the user to reconfirm this limitation. Keep canonical source URLs in production HTML, use alt text and source context only as relevance hints, and report image-content status as UNVERIFIED. This does not block the native structural/layout QA pass.

## Result vocabulary

- `native_qa_status: PASS`: all required exact-byte static checks, browser checks, and all three quality dimensions pass for all three final files.
- `native_qa_status: PARTIAL`: all three candidates pass delivery safety and exact-byte publication, but one or more non-safety quality checks fail, are blocked, or remain unverified. Publish the report and send the nonce.
- `native_qa_status: FAIL`: an executed delivery-safety check fails (unsafe core contact behavior, unsupported or misleading content, unsafe forms/uploads, or invalid standalone HTML). Do not send the nonce.
- `native_qa_status: BLOCKED`: delivery safety or exact-byte publication cannot be verified, or the live assignment/lock is invalid. Do not send the nonce.
- `image_content_status: UNVERIFIED`: image pixels, relevance, crop, original resolution, or reuse terms were not established. This is informational and never blocks native QA.

Do not report a separate official-suite, full-parity, or external-review status. Those checks are outside this skill's ChatGPT-native QA scope.
