# ChatGPT-native runtime and QA

The worker's generation, QA, and QA-report creation run in the active ChatGPT session. The worker publishes native-qa.json together with exactly two final candidate HTML files (Forty and Story); the existing post-nonce GitHub validator independently certifies all three committed files. Do not retrieve or reconstruct GitHub runner chunks, transfer repository scripts into Python Run, invoke the separate official 27-check suite, or depend on an unsupported cross-runtime handoff.

## One-time session preflight

Before generation, check only the capabilities this run needs:

1. Can this session save the two candidate HTML files and local QA artifacts to a downloadable output location? The first Python cell must be an isolated output preflight only; do not combine directory creation with imports or candidate-generation logic that could continue after a failure. Check the established downloadable root, create a fresh run-specific child directory and its `evidence/` subdirectory inside `try`, then create, read back, compare, and delete a canary file inside `evidence/`. Catch `OSError`/`PermissionError` from both `mkdir` and canary operations and print the blocked status to the chat; never try to write an error JSON into the denied directory. Do not reuse an unrelated earlier run folder or probe multiple sibling paths under a denied root. If the exact existing run/evidence path is unwritable, treat that as a path-specific failure and consult the approved output-storage failover procedure below. A fallback must be a separately documented, writable, downloadable location or an explicitly supported Files/Library-to-runtime workflow with end-to-end byte read/write verification; never assume a Library folder, /tmp, or the working directory is usable. Do not change ownership or permissions. Do not generate candidates or make production writes until either the original path or a valid fallback passes preflight. A tool-service rate limit that prevents the cell from running is not an output-storage failure. While waiting for a momentary rate-limit retry, read-only source research and planning may proceed, but no candidate may be generated/saved and no production lock or repository state may be written. If the cell ran and found a filesystem permission/storage error, do not generate candidates or make production writes yet. For an existing run, apply the Existing-run output-storage failover procedure below before stopping; for a new run, test only separately documented alternate output locations. Read-only research and planning may continue while the supported storage route is established.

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

Do not execute the source-research or generation cells unless output_storage_ok is True.

#### Existing-run output-storage failover

For a resumed run, first test the exact recorded run/evidence directory. If a filesystem operation returns PermissionError or another confirmed path-specific write error, do not repeatedly retry that directory and do not conclude that all storage is unavailable.

Use this bounded fallback order:

1. Inspect the documented downloadable roots and supported Files capabilities available in this runtime. An alternate root is eligible only when the runtime documentation or an exposed supported tool explicitly establishes that it is writable, downloadable, and usable by the remaining Python/QA/publication workflow.
2. A Files/Library folder is eligible only if the current runtime explicitly supports materializing or otherwise exposing it to the worker runtime and writing, reading back, and byte-verifying the staged artifacts end to end. A Library folder's existence or successful upload alone does not prove Python can write to it or that the worker can use it for QA.
3. Test each distinct documented alternate mechanism once with a canary write/read/byte-compare/delete. Do not guess paths, probe sibling directories under the denied root, or use an undocumented temporary directory.
4. If it passes, stage the same run under a deterministic run-scoped location such as <approved-alternate-root>/website-poc-staging/<existing-run_id>/. This is storage failover for the existing run, not a new run: preserve job, assignment, worker, lock, and run identities. Leave the original directory and checkpoint untouched. Copy the checkpoint as exact bytes, verify byte count, SHA-256, and byte-for-byte read-back, then record both paths and the failover evidence in the staged checkpoint.
5. Verify the alternate location supports candidate generation, QA reads, local evidence/checkpoint updates, exact-byte checks, and the documented GitHub publication bridge. Keep the canonical private results path, atomic three-file commit, read-back, nonce, and Actions/finalizer process unchanged.
6. If no eligible alternate mechanism passes or it cannot support all remaining operations, stop artifact-dependent work and report each tested route and its result. Do not change permissions/ownership, use privilege escalation, or create a replacement run to evade the failed path.

For a new run, the normal documented downloadable root remains preferred. This fallback does not authorize switching workers/executors to evade account quotas or runtime limits.

2. Is Python Run available, and can it read the exact saved bytes and calculate SHA-256?
3. Is Playwright importable, and can it drive the worker's native Chromium executable? Playwright is the automation client; its managed browser download is not the browser for this worker. Locate only a browser installed in the worker environment, preferring an explicitly configured `CHROMIUM_PATH`, then `shutil.which()` for `chromium`, `chromium-browser`, `google-chrome`, `google-chrome-stable`, or `chrome`, then the platform's standard system-browser locations. Resolve the path, verify it exists and is executable, and reject paths inside a Playwright package or browser cache. Launch only that exact path with async Playwright, for example `await p.chromium.launch(headless=True, executable_path=native_chromium_path)`. Never call `p.chromium.launch()` without `executable_path`, and never fall back to Playwright's managed browser. Do not install or download a browser. Read `browser.version` and smoke-test with `page.set_content()`; do not use local HTTP navigation for this check. Record the resolved executable path and browser version. If no worker-installed executable is found or it fails to launch, record the discovery result and exact launch error, continue all independent static and delivery-safety checks, and mark browser-dependent checks BLOCKED. When local browser checks are unavailable, record those local checks as BLOCKED and continue candidate delivery if all delivery-safety gates pass. Do not report local browser PASS or overall QA PASS when browser-dependent checks are blocked. Record the actual local browser capability and check outcomes in native-qa.json.
4. Can the selected Chromium accept the exact HTML using `page.set_content()`, set 1440×900 and 390×844 viewports for the full check set, measure contact layout at 768×900, and save local QA screenshots? Screenshots remain local-only; the worker never uploads them.
5. Are the GitHub publication operations available in the connected integration? Inspect the actual tool inventory and complete schemas for blob creation/read-back, tree creation, commit creation, and non-forced ref update. This is a read-only capability check only: do not create synthetic fixture blobs or perform test writes before acquiring the lock. The first actual candidate blob creation under a valid lock tests authenticated write access. Record tool/schema observations in evidence/run-state.json under publication_capability; never include credentials, tokens, or headers. Use direct Base64 tool-argument transport for actual candidate files and verify each actual blob's exact bytes, byte count, SHA-256, and Git blob identity. Use Files only if direct transport is demonstrably unavailable or payload-size-limited; bounded fallback retries and cleanup are governed by the evidence contract and are never independent publication gates.

Use the active notebook event loop correctly: `await main()` when it is already running; do not call `asyncio.run()` in a running loop. Prefer `async with async_playwright() as p:` so the Playwright manager is cleaned up by its context manager. Close the browser in a `finally` block, but do not additionally call `p.stop()` from that pattern. Read `browser.version` as the documented string property, without calling or awaiting it. Do not wait for network idle. Record observed worker-runtime capabilities once in the local `evidence/run-state.json`; the worker records its observed runtime/browser capabilities in `native-qa.json`.

### Transient Python/analysis-service recovery

Distinguish a tool-service failure from a completed capability check. Messages such as `Analysis Errored`, an unavailable Python/data-analysis service, or a cell cancellation before it returns a result mean the check has **no result**; they do not prove Python or Chromium is unavailable and are not candidate failures. A previous invocation's error is never the current invocation's capability result: each fresh worker invocation must make its own one-cell runtime/output preflight after it sees an assigned job and before it acquires or replaces the global lock. Do not inherit a prior worker's `BLOCKED` label as a current check result.

A generic message such as “I can't do more advanced data analysis right now” is not by itself an account quota, an actual GitHub publication failure, or a reason to wait for a new user request. Apply the bounded recovery below during the same worker invocation. Do not abandon completed local work or report a publication blocker before attempting the prescribed fresh minimal probe, unless the runtime explicitly reports a quota/reset window or prevents any further tool call. If the probe remains unavailable, mark only the Python-dependent operation `INTERRUPTED` or `BLOCKED` as appropriate, record the exact service message and attempts, preserve the same run directory and lock state, and continue any safe independent work. Do not route around an explicit quota by switching workers or executors.

For a momentary tool rate limit (for example, an explicit `429` or brief “try again” response without an account-quota/reset notice), do not end the invocation immediately. Keep the failed cell unchanged and do not replay it. While waiting for its stated retry interval—or 30 seconds when no interval is given—continue only independent read-only preparation: reread the current assignment and lock, fetch current skill references, research the assigned business using available read-only sources, and prepare a source-fact/design plan in working context. Do not generate or save candidates, acquire/replace a lock, or write GitHub state while output preflight is unconfirmed. Then run a fresh minimal cell that performs only the output canary. If the first retry is still explicitly momentary-rate-limited, do one final retry after the stated interval (or a further 30 seconds); cap at three total preflight attempts. When it passes, immediately reread assignment and lock, acquire/resume only if still eligible, create the fresh run directory and checkpoint, and continue using the read-only preparation. If state changed, discard that preparation and follow the new live assignment. If a preflight cell actually runs and reports a filesystem permission/storage error, do not retry the same denied path or probe sibling paths under its root. Apply the Existing-run output-storage failover procedure above to test distinct, documented alternate mechanisms once each; stop artifact-dependent work only when no eligible fallback passes.

Run directories and notebook files are local to the runtime that created them; they are not automatically shared across chats, accounts, workers, or fresh Python environments. Resume a prior run only when the current invocation can access and verify its exact directory and checkpoint. Never report historical paths, hashes, or checkpoint statuses as evidence for a new runtime.

### Alternate access to an existing local artifact

If the normal Files interface cannot reopen an artifact that was already saved by this same worker runtime, a bounded alternate local-file route may be used **only when the runtime explicitly exposes an authorized local filesystem/container interface** and the artifact's exact path was recorded by the current run or its verified checkpoint.

1. Use only that exact recorded path and the authorized local-file interface. Do not guess paths, search unrelated directories, inspect arbitrary host files, or substitute a similarly named artifact.
2. Read the original artifact from that path as bytes. Do not reconstruct it, reserialize it, normalize its contents, or create a replacement from partial excerpts.
3. If the exact path is not accessible through an explicitly supported interface, treat this alternate route as unavailable and continue only with the documented remote-recovery routes. Do not switch workers or executors to evade a runtime or account limit.
4. This subsection grants no new publication or resume authority. Apply the existing [recovery procedures](recovery-procedures.md) for all integrity verification, assignment and lock checks, checkpoint reconciliation, and decisions about whether work may resume. No artifact may be used or published merely because it could be opened through the alternate route.

This is a local-access fallback, not a general filesystem capability: availability must be established in the current runtime, and paths from prior chats, accounts, workers, or fresh runtimes are not presumed accessible.

For production resume and missing-checkpoint decisions, use recovery-procedures.md and worker-lock-protocol.md. For publication and nonce mechanics, use evidence-contracts.md. This matrix governs only current-session capability and Python/Chromium recovery.

- Keep Python work in short, phase-specific cells. After a transient service error, do not replay the failed large cell. Make at most one bounded recovery attempt with a fresh, minimal Python cell when the tool is available again. The probe should only confirm execution and basic filesystem access to the already-approved run directory; do not rerun source research, regenerate successful candidates, repeat the output-storage canary, or repeat a capability probe that completed successfully. A fresh production invocation is different from an in-run retry: it performs its own single current preflight and does not rely on the prior invocation's error or retry count.
- Classify explicit account usage caps separately from transient service errors. If the service says the account has reached a quota and names or implies a reset window, do not retry Python during that window and do not route the work through another worker or executor to bypass the cap. Because the runtime/output gate has not passed, do not acquire or replace a lock and make no production writes. Leave the assigned job and any existing lock untouched. Report the actual quota message and queue state; the normal scheduled workflow will encounter the still-available assignment after capabilities return. Do not call a failed momentary service rate limit a quota cap unless the service actually reports a cap/reset window.
- When the exact directory is still accessible in the same runtime, reuse the same run ID and output directory; never create a second directory solely because the notebook kernel or service recovered. If the kernel reset, re-import dependencies and reconstruct state from saved files; do not assume notebook variables survived. If the directory is missing or unreadable, do not silently substitute another path under the old run ID: follow the production-restart rule above or stop before production writes when its conditions are not met.
- Maintain `evidence/run-state.json` as a mutable local-only checkpoint, updating it after each completed phase and candidate write/advisory-QA unit. Do not upload it. All screenshots and other per-viewport artifacts are local QA materials only; the worker publication set is exactly candidate-forty.html, candidate-story.html, and native-qa.json. The worker creates the report and its `run_state_snapshot`. Record job/lock IDs, last completed phase, candidate hashes/publication state, each check unit and status, and any exact error plus next recovery action. A checkpoint never turns an interrupted or unrun check into PASS.
- Once Python is available, verify the checkpoint and re-hash saved candidates and any retained local screenshots before resuming. Resume the first incomplete phase and only the interrupted or digest-invalid QA units; keep completed, digest-matched evidence. Do not repeat source research, regenerate a candidate, or rerun a completed viewport check unless its input digest changed or the saved result is missing/invalid.
- If the one recovery probe also fails or the service remains unavailable, stop only the Python-dependent work that cannot proceed. Continue every remaining task supported by the available tools, including source notes, GitHub reads/writes already authorized, organizing already-saved local outputs, and reporting. Deliver every existing verified file; do not claim a missing or unverified artifact. Report the exact last completed phase, the same run directory, complete versus interrupted artifacts/checks, and the next resumable phase. Do not loop retries or use another executor to bypass an explicit account cap. A completed check that actually reports Python/Playwright/Chromium unavailable follows the normal degraded-capability rules below, not this transient-recovery path.

For resilience to cell timeouts, separate generation, static validation, and browser QA into bounded batches. Generate and save one candidate at a time, then verify its saved bytes before proceeding. Prefer one candidate and one viewport/check group per cell; never combine all candidates, all viewports, and repairs into one long cell. Save each check result and any local screenshot immediately and checkpoint before the next unit. The worker does not assemble or publish the evidence package. Use `try/finally` for browser closure and checkpoint only after the associated output has been verified. A failure in one unit must not discard results already saved for other candidates or viewports.

### Authenticated connector-to-Python file transfer

The authenticated GitHub connector and the Python execution tool do not share memory or a filesystem. However, a verified **model-mediated Base64 relay** is available for UTF-8 repository files when the exact connector response can be carried in a Python tool call. This is a supported fallback, not a direct connector-to-runtime API or automatic file bridge.

1. Retrieve the exact file through the authenticated GitHub connector, pinned to the already verified commit. Prefer `fetch_file(..., encoding="base64")`; record and check the returned repository blob SHA and encoding. The connector's Base64 response may contain line wrapping or transport whitespace.
2. Pass the returned Base64 string unchanged as a literal in a Python execution call. In Python, remove only Base64 transport whitespace (for example, `compact = "".join(payload.split())`), decode with `base64.b64decode(compact, validate=True)`, and require `base64.b64encode(raw).decode("ascii") == compact`. Do not decode/re-encode the file as text, normalize newlines, or parse and serialize it.
3. Write `raw` with `Path.write_bytes()` to the approved run directory. Immediately read it back and verify byte-for-byte equality, byte count, SHA-256, and Git blob SHA-1 using `SHA1(b"blob " + str(len(raw)).encode("ascii") + b"\\0" + raw)`. Require the computed Git blob SHA to equal the verified tree/blob SHA from GitHub before QA or publication.
4. Use one file per bounded transfer call where practical. Record the source commit, path, connector route, expected blob SHA, local byte count, SHA-256, and exact verification results in the local checkpoint. Keep the Base64 payload out of logs and reports. This section describes the reverse direction (GitHub connector to local Python) for retrieving repository files; its stop condition does not apply to candidate publication. For publication (local Python to GitHub), a direct Base64 argument truncation requires the separate Files Base64 upload/read bridge in the evidence contract. Do not manually copy or reconstruct either direction.

A small fixture transfer was verified in this runtime: authenticated `fetch_file(encoding="base64")` content was relayed into Python, written to `/mnt/data`, and read back with exact Base64 round-trip and Git blob SHA equality. Python filesystem writes work, but direct authenticated GitHub API access from Python is not available in this runtime profile (no GitHub credential is exposed and external DNS/network access failed in the probe). The GitHub connector's repository-file and blob methods return strings, not local paths or reusable Files file IDs. `files__materialize` only accepts an existing Files file ID; it cannot ingest an arbitrary connector response. GitHub user-attachment and Actions-artifact download methods can return reusable file references, but they are not generic repository-file export routes; the worker contract prohibits use of the Actions artifact API. Do not invoke those routes to transfer candidate files.

### Remote checkpoint recovery relay clarification

For remote GitHub-to-Python checkpoint recovery, follow the per-file execution sequence in [recovery-procedures.md](recovery-procedures.md#6401-exact-byte-recovery-execution-bounded-per-file-relay). Retrieve one exact artifact at a time from the authenticated connector, pinned to the verified commit; relay that artifact's Base64 payload unchanged in its own bounded Python call; strictly decode, write/read back, and verify byte count, SHA-256, and Git blob SHA before marking it verified. The connector and Python runtime do not share memory or a filesystem. This model-mediated relay is supported when the complete response can be carried safely; it is not an automatic file bridge.

Do not confuse transfer directions: the Files Base64 upload/read bridge described in evidence-contracts.md is a local-Python-to-GitHub publication fallback when candidate upload arguments are truncated. It is not the default or a substitute for remote GitHub-to-Python recovery. Do not invent a Files file ID or use Actions artifacts to bridge repository blobs. If a remote payload cannot be relayed intact, record the exact failure and use only an actually supported authenticated retrieval route; never manually reconstruct bytes.

### GitHub publication and nonce authority

Publication mechanics, transfer routes, per-file ledgers, atomic commit, exact-byte read-back, nonce authorization, and post-nonce Actions observation are defined only in evidence-contracts.md. Follow that reference; do not reproduce its publication sequence here.

## Known Wix image limitation

Use the image-specific runtime rule in source-research.md. Do not repeat known failed image probes for an unchanged runtime profile; keep image pixels/load/relevance/resolution UNVERIFIED when they cannot be observed.

## Result vocabulary

- `native_qa_status: PASS`: all required exact-byte static checks, browser checks, and all three quality dimensions pass for every submitted candidate.
- `native_qa_status: PARTIAL`: every submitted candidate passes delivery safety and exact-byte publication, but one or more non-safety quality checks fail, are blocked, or remain unverified. Publish the report and send the nonce.
- `native_qa_status: FAIL`: an executed delivery-safety check fails (unsafe core contact behavior, unsupported or misleading content, unsafe forms/uploads, or invalid standalone HTML). Do not send the nonce.
- `native_qa_status: BLOCKED`: delivery safety or exact-byte publication cannot be verified, or the live assignment/lock is invalid. Do not send the nonce.
- `image_content_status: UNVERIFIED`: image pixels, relevance, crop, original resolution, or reuse terms were not established. This is informational and never blocks native QA.

Do not report a separate official-suite, full-parity, or external-review status. Those checks are outside this skill's ChatGPT-native QA scope.


## Authoritative `runtime_profile` values

The worker-authored `native-qa.json` field `runtime_profile` is a machine-validated enum, not a QA grade or parity label. It MUST be exactly one of:

- `chatgpt_native`: generation and browser QA were performed in the active ChatGPT worker session using its available native Python/Playwright/Chromium runtime.
- `browser_github_limited`: the explicitly supported limited-GitHub browser runtime was used.

Do not emit `full_parity`, `full-parity`, `partial`, `PASS`, or any other value as `runtime_profile`. In particular, `full_parity` is not a runtime profile and must not be used to describe successful full native browser QA. Record QA completeness separately in `native_qa_status`, and record observed browser capabilities in the `browser` object. Do not infer a runtime profile from the QA outcome. Select the profile from the actual execution environment and preserve that exact value in the published report.

## Native QA requirements

Assess functional, visual, and experience quality using the rubric below. These dimensions are quality assessments, not delivery-safety gates. Record non-PASS findings accurately; use PARTIAL when delivery safety passes. The six-image and image-ledger contract is defined only in source-research.md.

## Exact-byte static checks

Run against each final saved HTML file and retain its byte count and SHA-256:

- Complete HTML5 document with doctype, `html`, `head`, `body`, closing tags, language, nonempty title, viewport metadata, exactly one `main`, exactly one nonempty `h1`, and a nonempty embedded stylesheet.
- No required external stylesheet, script, build step, sibling asset, or unresolved local file reference. IDs are unique and same-page fragments resolve.
- Required Forty or Story template structure is present. All nine root palette tokens must exactly match the assigned template palette. The rendered page must also satisfy the mandatory palette-identity check: Forty is predominantly light/green; Story is predominantly light/charcoal. A dark/navy Forty canvas or predominantly dark Story canvas is a palette-identity failure, not a minor token deviation. Record the rendered non-photographic area measurement and contrast evidence. No visible template demo copy remains.
- HTML5 UP/template and CC BY 3.0 credit is present in source comments in the HTML document and embedded stylesheet, but absent from visible page text/UI. Do not use a visible attribution footer.
- All buttons have an accessible name. Every form field has a label or accessible name. Collapsed mobile navigation uses an accessible real button, accurate `aria-expanded` state, and working open/close behavior. Do not require a particular hamburger DOM structure.
- Contact-form behavior follows captured source evidence. If the source form is `PRESENT` and its field schema is captured, preserve its identifiable non-upload fields and use a clearly disclosed non-submitting demo Send control. If form presence is `PRESENT` but the schema remains `UNVERIFIED` after the bounded alternate-source attempt, preserve all identifiable fields; do not invent unidentified controls. If none are identifiable, omit the form and inquiry fields, use verified contact actions, and record the source-fidelity limitation and lack of full form parity. This documented limitation alone does not fail native QA; the candidate must still pass every executable check and must not claim form parity. If `ABSENT`, keep the candidate form-free. If presence is `UNVERIFIED`, follow the source-research safe fallback: do not add a form or inquiry fields, use only verified contact actions, and record the source-form status as `UNVERIFIED`. A candidate that adds an unsupported form or contradicts an identified source field fails this check.
- No candidate offers file upload: reject file inputs, upload/attachment labels or controls, drop zones, and file-picker UI. Record each omitted source upload as `POLICY_NO_FILE_UPLOAD` with source position and evidence.
- Every Wix production image URL is canonicalized to the observed original `/media/<asset-id>` URL. Preserve the discovered transformed URL and source location in evidence. Do not embed image bytes.

A failed static check is a quality finding unless it violates the delivery-safety gate: truthful source-grounded content, safe core contact actions, no unsafe forms/file uploads, or standalone HTML document integrity. Never mark an unchecked condition as PASS. The worker may publish PARTIAL when those four delivery-safety checks pass even if other static checks fail or remain unverified.

The QA harness is part of the runtime and must be validated before its
results are used. Follow the harness-construction, smoke-test, bounded-cell,
error-isolation, and recovery requirements in
[the runtime capability matrix](#one-time-session-preflight).
A harness exception is neither a candidate pass nor a candidate failure;
preserve completed results, identify affected checks, and rerun them only
after correcting and smoke-testing the harness. This document defines the
required QA checks and result interpretation, not a second implementation
manual for the Python/JavaScript harness.

An `asyncio.CancelledError` or notebook-level cancellation means the QA matrix was interrupted. Record it as incomplete, not as a candidate pass/failure. Close browser resources in `finally`, do not present partial outputs as complete evidence, and resume only with a bounded clean rerun after addressing the interruption cause.

## In-session Chromium checks

Preflight Chromium once, then run the full browser check set on the exact final HTML bytes at **1440×900** and **390×844**. Also render at **768×900** for the contact/form fit measurements below, near a common layout breakpoint. Use `page.set_content()` when supported and do not wait for network idle.

At desktop and mobile viewports, measure and record:

- Hero, main, and required section geometry; viewport-edge hero width; and horizontal overflow.
- Hero coverage and composition. Record geometry and any uncovered bands or awkward cropping. The 2 CSS pixel edge tolerance is a precision quality target, not a candidate-delivery gate. A CSS/color hero treatment is valid when no suitable photo is available.
- Visibility and placement of the H1 and primary CTA; the CTA must fit in the first viewport.
- Computed text/background contrast for visible CTAs, including the header/navigation **Contact** link. Record contrast below 4.5:1 or unmeasurable contrast as a visual-quality finding. Preserve basic readability and a usable core contact action; do not block delivery solely on a contrast measurement.
- Header navigation counts and link limit; mobile menu initial hidden state, open/close by click, Enter and Space, Escape close, focus return, and visible focus indicator.
- CTA arrow absence, form non-submission behavior, and console/runtime errors relevant to the candidate.
- Contact layout at all three widths: measure the contact container, form, labels, and controls; confirm no horizontal clipping, overlap, or unexpected narrow columns. If a two-column form grid is active, each input must be at least 160 CSS pixels wide; otherwise the form fields must stack. Do not allow nested section/container padding to collapse the form's usable width. Record the form and field-grid dimensions in evidence.

Capture a desktop and mobile viewport PNG per candidate when supported, plus a focused contact-section screenshot at desktop and mobile sizes whenever the source has a contact form. These screenshots are local QA artifacts only: record browser/version, viewport size, local screenshot path, and candidate digest; inspect the contact screenshots for cramped controls, doubled gutters, clipped labels, and awkward stacking. The worker must never upload screenshots or include them in its publication set. If the session cannot expose saved PNG pixels, say screenshot pixel inspection was unavailable; geometry and interaction measurements may still pass independently.

## Remote images and screenshots

Remote Wix image retrieval and image-pixel inspection are not required QA checks in this runtime. Do not retry the known Wix limitation on every run, and do not treat missing remote image loads as candidate layout failures. If Chromium reports image elements incomplete, record `remote_images: UNAVAILABLE_KNOWN_RUNTIME_LIMIT` and classify the screenshots `layout_only_missing_remote_images`. Do not claim image relevance, crop, alt accuracy, decoded dimensions, resolution, or reuse terms were visually approved. Keep `image_content_status: UNVERIFIED`; it does not block `native_qa_status`.

Source-research uncertainty is reported separately from native rendering and interaction QA. An unverified source form must trigger the form-free safe fallback above; record the source-fidelity limitation in `evidence/index.md`. It is not itself a native QA failure. Native QA still fails if the candidate invents a form, inquiry field, contact detail, or submission behavior.

Use image URLs and observed alt text only as source-grounded placement hints. Do not invent substitute assets, embed image bytes, or create an external review request unless the user specifically asks for one.

## Pass rule and repair loop

`native_qa_status: PASS` requires every required static and executable browser check above to pass for both exact final HTML digests. Use `PARTIAL` whenever the delivery-safety checks pass but any other static, browser, visual, or experience check fails, is blocked, or remains unverified. Browser preflight failure is therefore a PARTIAL outcome, not a reason to withhold the candidates or nonce. If a check fails, repair only delivery-safety defects or obvious, inexpensive issues; recompute the digest and rerun checks affected by changed bytes. Do not repeat identical repairs or claim results for superseded bytes.


## Design system and quality rubric

## Required quality dimensions

Every candidate must meet all three dimensions below. They are equally
required; a strong result in one dimension does not compensate for a weak
result in another. Evaluate the finished experience in the context of the
business, its source material, audience, and chosen template.

### Functional quality

The site must be usable and dependable: navigation, links, CTAs, responsive
behavior, accessible controls, and any represented interactions must work as
intended. Forms must follow the source-evidence and no-submission rules. Do
not include inert controls, misleading affordances, broken destinations, or
behavior that depends on unavailable services.

### Visual quality

Evaluate the rendered page using the observable rubric below. Each indicator
must be satisfied; a strong result elsewhere does not offset a visible
defect.

- **Hierarchy and scanability:** The business identity, primary message, and
  primary action are immediately distinguishable. Heading levels and section
  emphasis guide the eye in a logical order. PASS: the hero communicates who
  the business serves and what to do next. FAIL: several elements compete
  equally, the main message is buried, or headings look like unrelated styles.
- **Typography and spacing:** Type sizes, weights, line lengths, and spacing
  form a consistent system; text is readable without crowding or arbitrary
  gaps. PASS: related sections share spacing logic and body copy is
  comfortably readable. FAIL: inconsistent scales, cramped text, awkward
  line breaks, or large unexplained empty areas.
- **Color and contrast:** Colors have deliberate roles and text remains legible against its actual surface. Required CTA contrast checks must pass.
  PASS: accent colors consistently identify actions and supporting surfaces.
  FAIL: low-contrast text, random accent use, or controls that visually
  disappear into their backgrounds.
  Apply WCAG 2.2 AA to all text, not only CTAs: 4.5:1 for normal text and
  3:1 for qualifying large text (24 CSS px regular or 18.66 CSS px bold).
  Check small uppercase eyebrow/section labels, captions, metadata, links,
  navigation, and form text against their actual rendered backgrounds.
  Measure after opacity, overlays, gradients, image treatments, and state
  styling. For text over images or variable backgrounds, maintain the required
  ratio across the full text area or add a stable contrast overlay/surface.
  Do not use muted gold or other low-luminance accent shades for small text on
  dark green/dark surfaces; use a lighter accessible shade or light neutral,
  and reserve muted accents for non-text decoration. Preserve the palette's
  overall character while repairing failing foreground/background pairs.
  Record the role, colors, measured ratio, threshold, and repair for each
  failure. A visible text contrast failure prevents visual-quality PASS.
- **Composition and finish:** Sections have purposeful proportions and
  alignment, with coherent transitions between backgrounds, images, and
  content. PASS: sections feel composed as one site and key content aligns
  consistently. FAIL: accidental gaps, clipped/crowded elements, repetitive
  blocks without hierarchy, or visibly unfinished sections.
- **Visual relevance and template identity:** Imagery, when used, has a
  defensible relationship to the business and section based on available
  source provenance, category mapping, and surrounding context. When image
  pixels are actually observable, assess the depicted subject and crop too.
  If pixels are unavailable, do not claim visual inspection or mark image
  content approved; record that limitation separately as UNVERIFIED. Lack of
  pixel access alone does not fail this indicator when the asset's provenance
  and intended section fit are defensible. When suitable imagery is
  unavailable, CSS, color, and typography must form an intentional visual
  treatment. The two supported candidates retain recognizable template identities
  and meaningful structural/content differences. PASS: a considered six-image set with defensible provenance, a unique hero,
  and at least three candidate-exclusive images supports the brand. FAIL:
  knowingly unrelated imagery, a stretched thumbnail, unsupported claims
  about unseen pixels, missing image count/uniqueness, or two near-identical
  layouts; the two templates may intentionally share the same palette.

### Mandatory template palette identity

Treat the assigned Forty/Story palette as a mandatory template identity, not a stylistic suggestion. The exact nine `:root` custom-property values are:

| Token | Forty · slot 1 — light/green | Story · slot 2 — light/charcoal |
|---|---|---|
| `--ink` | `#202b29` | `#242628` |
| `--ink-soft` | `#52615c` | `#5d6062` |
| `--paper` | `#f4f6f1` | `#f3f4f3` |
| `--surface` | `#ffffff` | `#ffffff` |
| `--accent` | `#285144` | `#45484b` |
| `--accent-dark` | `#1a352d` | `#252729` |
| `--accent-soft` | `#adc0a7` | `#d6d8d8` |
| `--accent-warm` | `#795f25` | `#86543f` |
| `--line` | `#d3ddd4` | `#d3d5d5` |

Forty must use a predominantly pale sage/off-white or white canvas and broad content bands, forest-green accents, and dark readable typography. Story must use a predominantly soft neutral grey/off-white or white canvas and broad content bands, charcoal text, restrained charcoal accents, and warm terracotta details. Story is **light/charcoal**, not dark/charcoal. Its full-bleed photographic hero remains mandatory; use an overlay that maintains readable text over the actual image. Do not allow original scaffold defaults to override the assigned tokens or identity. A dark/navy Forty canvas or predominantly dark Story page is a visual-identity failure.

Assess rendered surfaces, not only CSS declarations. Excluding photographic pixels and the photographic hero, at least 70% of the remaining non-photographic page area must use the assigned **light** background family for both candidates. Record the measurement method, viewport(s), and observed percentage. A correct token table with incorrect rendered surfaces is not a pass. Palette identity failure prevents visual-quality PASS and must be recorded as a failed `color_and_contrast` and `visual_relevance_and_template_identity` finding; it is not waived as a minor token deviation. Delivery may remain PARTIAL only under the existing delivery-safety policy, with the failure explicitly recorded.

### Experience quality

Evaluate the complete journey, not the number of effects. Each indicator
must be satisfied in the context of the business and the chosen design.

- **Orientation and next steps:** Visitors can tell where they are, what the
  business offers, and how to take the next useful step. PASS: navigation,
  section labels, and primary CTA reinforce a clear path. FAIL: visitors must
  guess where key information or contact actions are.
- **Content flow:** Information appears in a useful order, with sections
  answering likely visitor questions and transitions that make the page
  coherent. PASS: service/value information leads naturally to proof or
  details and then contact. FAIL: abrupt topic jumps, duplicated content, or
  important information stranded in an unexpected place.
- **Affordance and feedback:** Interactive elements look actionable and
  communicate their state or result; controls do not imply unsupported
  behavior. PASS: a menu opens/closes accessibly and a CTA clearly navigates
  to its destination. FAIL: inert buttons, ambiguous click targets, or
  interactions with no understandable outcome.
- **Responsive continuity:** The same essential content and actions remain
  discoverable and comfortable across desktop, tablet, and mobile. PASS:
  navigation, reading order, and contact actions adapt without clipping or
  awkward stacking. FAIL: hidden key content, horizontal overflow, cramped
  controls, or mobile layouts that lose the page's intent.
- **Motion and interaction restraint:** Any motion or transition serves
  orientation, comprehension, feedback, or brand expression and remains
  unobtrusive. A calm/static page passes when its hierarchy and flow are
  complete. PASS: no motion is needed, or a subtle effect improves feedback
  without delaying access. FAIL: effects distract, obscure content, slow
  interaction, or exist only to decorate an otherwise unresolved layout.
  Motion must respect reduced-motion preferences and must not impair
  accessibility, performance, readability, or core usability.

Scroll reveals, animation, hover states, micro-interactions, video, and WebGL
are optional techniques, not acceptance criteria. Do not award a pass merely
for including them or fail a candidate for omitting them.

A candidate receives a quality PASS only when all three dimensions are independently reviewed and meet the quality bar. Record concise, observable evidence for each indicator and any repair made in the candidate's QA result. If an indicator fails, repair it when a narrow, safe, inexpensive correction is available and reassess the affected dimension. Otherwise record the finding and use PARTIAL when delivery safety passes. Do not claim PASS when a dimension was not meaningfully assessed.

### 5. Generate candidates
Create two distinct complete documents (Forty and Story) from the same verified source brief. Each must include:
- `<!doctype html>`, `<html>`, `<head>`, and `<body>`; useful title and meta description; semantic sections and logical heading hierarchy.
- Exactly one embedded `<style>` element; no external CSS or build dependencies. Inline, dependency-free JavaScript is permitted only for the accessible mobile navigation, a clearly disclosed non-submitting form demonstration, or small progressive-enhancement motion. Keep content and core navigation usable without JavaScript, honor reduced-motion preferences, and do not add external scripts, analytics, storage, or network submission behavior.
- A full-bleed, edge-to-edge photographic hero using that candidate's unique hero image from its six-image set. The hero image must not be used by another candidate in the same run. Prefer business-owned source imagery; use a relevant Pexels or Unsplash image when the source site does not provide a suitable hero. Use deliberate `cover` cropping and focal positioning, a readable contrast treatment, and a primary CTA visible in the first viewport on desktop and mobile. An observed source URL remains usable when the runtime cannot fetch it; report image-load status honestly. For Story, override the scaffold's `image-position-right` split-banner CSS: its unique hero photograph must cover the complete viewport-height banner, with headline, supporting copy, and primary CTA layered over the image. Do not put the image below a separate text-only hero or use an image-free color panel.
- The verified source logo when available, with sensible sizing and preserved proportions.
- Source-grounded copy, contact details, and form schema supported by the source brief. Record image validation limits as specified in the image policy; unavailable image pixels do not block native QA.
- Primary CTA labels and icons without arrow glyphs or arrow icons. Every visible CTA, including the header/navigation Contact CTA, must measure at least 4.5:1 text contrast against its rendered background at desktop and mobile.
- Responsive navigation. When navigation collapses on mobile, implement a working accessible hamburger/menu interaction (inline, dependency-free JavaScript is allowed for this interaction). Use a real button with an accessible name, `aria-controls`, and synchronized `aria-expanded`; start with the menu hidden/collapsed; support keyboard activation and touch; allow closing by the toggle and Escape; return focus appropriately; preserve visible focus; and ensure menu links work. Do not create inert controls. A no-script alternative is acceptable only if it provides equivalent discoverable open/close and keyboard behavior and passes the same browser checks.
- Responsive layout, accessible labels, visible keyboard focus, and reduced-motion support.
- Contact layout must have one horizontal content gutter per edge. Do not put a padded `.section-pad` contact section inside a template wrapper that already supplies horizontal padding. Let the contact copy/form columns and the form's field grid stack before their available widths become cramped. When a two-column field grid is used, each input must have at least 160 CSS pixels of rendered width; otherwise switch the field grid to one column. Keep labels and controls inside the form box without overlap or horizontal clipping.
- Meaningful layout and content differences that satisfy each template's defining structure—not merely different colors or typography.

Never include fictional contact information or a placeholder that could be mistaken for real information. Avoid adding interactive controls that do not work. The six-image, source-first, uniqueness, and provenance requirements are defined only in the Candidate image sourcing and provenance section of source-research.md.

