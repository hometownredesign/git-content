## Current candidate set

Only Forty (slot 1) and Story (slot 3) are supported for Phase 1. Landed (slot 2) is retired for Phase 1: never recover, generate, repair, QA, or publish it in a Phase 1 run. This does not rewrite or reject immutable legacy three-candidate assignments already held by content-post Phase 2; that repository's own assignment and template_id contract governs them. A standard Phase 1 checkpoint contains exactly `candidate-forty.html`, `candidate-story.html`, and `native-qa.json`.

### 6.4.0 Remote checkpoint recovery: preserve before regenerate

This procedure runs before candidate generation or repair whenever a queued
job has any prior result directory, publication record, candidate blob SHA,
or local checkpoint reference.

1. Revalidate the live assignment and lock using the single-lock protocol.
   Resolve the current private results branch head and inspect a complete,
   branch-pinned recursive tree. Never write to an expired or mismatched
   lock-scoped path.
2. Inspect the two supported candidate paths (Forty and Story) and the QA-report path individually. Record
   each path as `REMOTE_PRESENT`, `REMOTE_ABSENT` (only when absence is
   proven by the complete tree), or `REMOTE_UNRESOLVED` (retrieval route
   failed or tree completeness is unknown). Do not convert a 404 from one
   retrieval endpoint into `REMOTE_ABSENT`.
3. For every `REMOTE_PRESENT` candidate, fetch its exact blob. Try the
   documented authenticated blob-read route first, then the supported
   Contents API/raw-content fallback against the same resolved commit. Decode
   only according to the observed response contract. Reconstruct the local
   file byte-for-byte, calculate Git blob SHA-1 with Git object framing,
   byte count, and SHA-256, and require the SHA-1 to equal the tree blob SHA.
   If decoded-text retrieval is not lossless, switch to a Base64-capable
   fallback; never normalize HTML or invent bytes.
4. Record the source commit, path, original blob SHA, retrieval route,
   byte count, SHA-256, and verification status in the local checkpoint.
   Only verified recovered bytes may enter Chromium, static QA, or repair.
5. Run native QA against the recovered bytes. If only the report is absent,
   create only the report and construct the final tree using the two
   original candidate blob SHAs plus the new report blob. If a subset of
   candidate slots is genuinely absent, generate only those slots and retain
   every existing verified blob unchanged.
6. Publish the complete three-file checkpoint in one tree/commit and verify
   all three paths after commit. Recheck live assignment/lock before writes and
   before nonce. Never recreate an existing candidate blob just to simplify
   the tree operation.

A recovery failure is terminal only after all documented retrieval routes
have been attempted within their bounded limits and no verified local or
remote copy remains. Record exact errors and last successful phase. A missing
local directory, lost notebook variables, missing screenshots, or missing
local ledger alone is never a blocker and never authorizes regeneration of a
remote candidate.

### 6.4.0.1 Exact-byte recovery execution: bounded per-file relay

Apply this subsection to every remote checkpoint artifact recovered under §6.4. It makes the existing exact-byte requirement operational; it does not change the accepted artifacts, integrity criteria, ownership rules, or nonce gate.

**Recover each file independently.** Process the existing checkpoint files in this order: `candidate-forty.html`, `candidate-story.html`, then `native-qa.json`. Use the exact path, source commit, and expected blob SHA established by the complete verified results tree. Do not fetch all payloads into one oversized response or combine retrieval, decoding, QA, and publication into one long operation.

For each file, perform and checkpoint these distinct stages before moving to the next file:

1. **Retrieve:** Call the authenticated GitHub connector for that exact path, pinned to the verified source commit, requesting Base64 when supported. Record the route, response encoding, returned blob SHA, and whether the complete payload was returned. A successful call that omits or disagrees with the expected SHA is not verified retrieval.
2. **Relay:** Pass that file's returned Base64 string unchanged into one bounded Python execution call. The connector and Python runtime do not share memory or a filesystem; this is a model-mediated relay, not a direct bridge. Do not combine multiple files' payloads in one Python call. Do not print or log payload contents.
3. **Decode and round-trip:** Remove only Base64 transport whitespace, decode with strict validation, and require re-encoding the decoded bytes to reproduce the compact Base64 string exactly. Do not decode/re-encode the file as text, normalize line endings, parse/reserialize JSON, or otherwise transform the bytes.
4. **Write and read back:** Write the decoded bytes with `Path.write_bytes()` to the approved current-run directory. Read the same path back and require byte-for-byte equality with the decoded bytes.
5. **Verify identity:** Calculate byte count, SHA-256, and Git blob SHA-1 using Git object framing (`SHA1(b"blob " + decimal_byte_length + b"\\0" + raw_bytes)`). Require the calculated Git blob SHA to equal the expected tree/blob SHA. Only then mark that file `VERIFIED` and allow it into local QA or repair.
6. **Checkpoint:** Update `evidence/run-state.json` immediately with the artifact path, source commit, expected blob SHA, retrieval route, observed encoding, retrieval/relay/decode/write/read-back/digest statuses, byte count, SHA-256, calculated Git blob SHA, and any exact error. Never store Base64 payloads or credentials in the checkpoint.

Use these per-artifact states: `PENDING`, `RETRIEVED`, `RELAYED`, `DECODED`, `WRITTEN`, `VERIFIED`, `INTERRUPTED`, or `FAILED`. A stage is complete only when its operation returned and its required assertion passed. Do not infer success from a tool call being initiated, a partial response, or a prior invocation's report. A failed artifact must not invalidate another artifact already marked `VERIFIED`.

**Bounded failure handling.** If a payload is truncated, malformed, missing, or cannot be safely carried into Python, record the exact stage and observed error. Do not manually reconstruct from excerpts, concatenate guessed fragments, silently switch to UTF-8 text, or claim the artifact is absent. Retry only through a documented, supported alternate authenticated retrieval route or a smaller independently verifiable retrieval unit supported by the connector contract. Inspect actual tool schemas before asserting a route exists. Do not use Actions-artifact download, unauthenticated public retrieval for private files, another worker/account, or an invented Files file ID. If no supported route can deliver the complete exact bytes within bounded recovery, stop only the dependent recovery phase and report the precise unresolved artifact and next safe action.

**Resume behavior.** On continuation, revalidate assignment and lock ownership first, then reconcile the current run checkpoint with the pinned remote tree. Reuse each local file only if its recorded path is accessible in the current runtime and its byte count, SHA-256, and Git blob SHA still match the expected remote identity. Otherwise recover only that file again. Do not repeat already verified transfers, regenerate candidates, or rerun QA until all required candidate bytes are verified. Once both candidate files are verified, revalidate them locally; then verify/reconcile the QA report. If the report is missing or invalid but both candidates are verified, create or rebuild only the report as permitted by the existing procedure, preserving the original candidate blob identities.

**Terminal diagnostic record.** Before stopping, report for each file: expected blob SHA; retrieval route and returned encoding; whether a complete payload was returned; whether Python received it; Base64 round-trip result; local write/read-back result; byte count; SHA-256; calculated Git blob SHA; exact failure/exception and attempt count; alternatives actually inspected/attempted; and the next resumable action. Distinguish `NOT_ATTEMPTED`, `INTERRUPTED`, `FAILED`, and `VERIFIED`. “Retrieval started but reconstruction not completed” is not an adequate diagnostic.

### 6.4.1 Automated repair passes: decision rules and safe-fix boundaries

Treat repair as a bounded, optional quality-improvement loop—not as a prerequisite for delivery. First classify each finding as a delivery-safety blocker or a quality issue. Repair delivery-safety blockers and obvious, inexpensive quality defects when a narrow, low-risk fix is available. Do not redesign or repeatedly repair visual/experience issues to chase PASS. A request to preserve an existing candidate means preserve its verified content, template, and design except for a narrow supported repair. Apply the safe-fix rules below directly in the active ChatGPT session; do not retrieve or execute repository repair scripts. An attempted repair is not a pass; rerun affected checks against changed bytes, and report unresolved quality findings as PARTIAL.

**Repair decision process — follow in order for each candidate**

1. Read the latest static and browser reports for the exact candidate bytes, and the in-session reports actually produced. Identify failed check IDs, severity, viewport, selector/element, measured value, and evidence path. Classify each as delivery-safety blocker or quality finding. Do not repair from a vague visual impression or stale report. An unavailable image or screenshot inspection does not create a delivery blocker; keep image-content status UNVERIFIED.
2. Repair only a delivery-safety blocker or an obvious, inexpensive quality defect. Confirm any proposed change preserves the assigned template, verified source facts, contact/form schema, approved asset URLs, and standalone output constraints. If the issue is quality-only and not a safe quick fix, record it and continue.
3. Apply only a narrow, deterministic change supported by the report and source evidence. Record the before/after HTML digest, changed file/region, triggering checks, rationale, and exact repair outcome in the final `native-qa.json` `repair_history` section. Keep the original reports and screenshots locally; do not overwrite history.
4. Immediately rerun the affected native static checks and the available desktop, tablet contact-layout, and mobile Chromium checks against changed bytes. A repair pass changes the artifact, so previous QA/review results for that digest are invalid. Save fresh reports and any screenshots that are available, then update the digest. Screenshot capture/inspection is local QA evidence and never a publication or nonce prerequisite.
5. If the same check still fails, do not repeat the identical patch. Reassess the measured cause and allow at most one further distinct safe repair pass for a delivery-safety blocker. Otherwise mark the issue unresolved and stop repairing that defect. Never turn a failed or untestable check into PASS. Finalize after the final bytes and all published reports agree on the same digest; unavailable screenshots remain documented as unavailable.
6. After a deterministic harness exception, do not rerun the same cell unchanged. Correct the generator/evaluator or refresh stale source-derived inputs, run a syntax/fixture smoke check, then rerun the affected checks. If the same harness error persists, stop and record it as a harness error; do not keep retrying it as if it were a candidate defect.

**ChatGPT-native static review:** Run the required in-session static checks against the exact saved HTML and record each result. Check unique IDs and resolve every same-page `href="#…"` and form-fragment target to an existing ID. A broken link to a clearly identified existing section may be repaired by changing the target ID or link to that section. Record the before/after digest, then rerun those checks and every other static check affected by the edit. Do not mark static QA PASS from a selected subset: use PARTIAL if any required static checks could not run. If code execution is unavailable, report static checks as BLOCKED/UNVERIFIED; if delivery safety is verified, continue to PARTIAL publication and nonce.

**Safe-fix matrix**

| Defect family | Safe automatic repair, only when its trigger/evidence is present | Boundary / stop condition |
|---|---|---|
| Template layout markers and composition | Restore the selected scaffold's expected hero/spotlight classes on existing, correctly identified elements. For Story, mark an existing tile collection as the items region only when browser evidence shows the gallery/items marker is missing. | Do not fabricate missing sections, content, or media, change the assigned scaffold, or claim a signature passes from class names alone. If the required structure/elements are absent or ambiguous, regenerate or block. |
| Malformed CSS root declarations | When static/browser evidence shows a literal backslash-plus-`n` sequence between declarations in the `:root` block and required custom properties therefore fail to resolve, replace only those separators with actual CSS newline characters. Preserve every palette token value and all unrelated HTML/CSS. Confirm all nine expected custom properties resolve to non-empty computed values before measuring CTA contrast. | Do not globally replace escaped sequences or alter palette values. If the affected declarations are ambiguous, fix only the exact malformed root block and use the computed-style result to determine whether the repair worked. |
| Contact form cramped or clipped | Remove duplicate horizontal padding from nested contact wrappers; use the existing contact section in the assigned Forty or Story template without adding a second padded section. Adjust the contact-column or field-grid breakpoint so controls fit; when a two-column field grid produces inputs under 160 CSS pixels wide, stack the fields. Verify label/control containment and inspect focused contact screenshots at desktop and mobile sizes, plus tablet measurements. | Preserve all source-identifiable non-upload fields and the assigned template signature. Do not hide fields, shrink text below readable size, or remove disclosures to make the form fit. |
| Forty tile grid | Add the two-column desktop grid override only when the selected Forty layout has at least three existing tiles and three media tiles, and browser QA measured fewer than two desktop columns. | Do not create tiles or assign unrelated images to fill the grid. If tile/media inventory is insufficient, regenerate. |
| Invalid or inappropriate images | Replace an image only with an exact approved source or category-fallback URL already present in candidate inputs, and only when the static checker identifies the invalid/unapproved URL or the report identifies the relevant image slot. Preserve provenance and record the substitution. | Never invent, search for, transform, or silently substitute a URL. If image pixels are unavailable, do not claim semantic relevance or replace the source URL speculatively; mark image content UNVERIFIED without blocking the native QA status. |
| CTA contrast | Use browser-measured failing CTA selectors to add a narrowly scoped high-contrast treatment. Exclude full-card tile-link overlays so the repair does not cover tile photography. | Do not change the assigned palette tokens or apply a broad rule that damages unrelated controls. Rerun computed contrast at desktop and mobile. |
| First-screen CTA placement | If browser QA proves the CTA is below the first screen, move/use the exact measured CTA label and safe verified destination in the hero, after the H1, only when the destination is allowed and matches source evidence. | Do not invent a CTA, label, destination, contact endpoint, or duplicate an unsafe/off-site action. If the CTA cannot be tied to verified source evidence, do not insert it. |
| Mobile navigation | Normalize a uniquely identified, correctly controlled mobile nav's hidden/open visibility and measured open/close, Escape, focus, and keyboard behavior. Apply only when the menu control and controlled nav relationship are unambiguous. | Do not guess IDs, add a second navigation system, or inject behavior into ambiguous markup. If the menu cannot be uniquely identified or behavior remains failing, regenerate/manual fix. |
| Contact form and contact channels | Restore a field only from the captured source form schema when its omission is unambiguous; align/group verified contact-channel CTAs or mark the source contact region when the failed check and existing markup identify the target. Preserve exact field order, labels, types, required state, and non-submitting preview semantics. | Never invent, rename, reorder, or change a source field; never add a submission endpoint or imply submission works. Ambiguous field mapping or a form behavior mismatch requires source review and regeneration. |
| Missing demo Send CTA | When captured source inquiry fields are already present and the only failure is the CTA, add one accessibly named, enabled `<button type="button">Send inquiry</button>` after the fields and place the existing/required no-send disclosure adjacent to the contact group. Rerun all required native static and desktop/mobile browser checks for the changed file. | Do not add a field, endpoint, confirmation implying success, or script that submits/stores data. If there is no source form schema or the contact controls are ambiguous, do not fabricate a form; use verified contact actions or regenerate from source evidence. |
| Other generated visual defects | Apply a documented, narrowly scoped CSS repair only for a measured browser defect with a known target (for example, a contrast or label treatment), then rerun. | “Looks wrong” alone is not a deterministic repair instruction. Do not alter source claims, imagery, template identity, content hierarchy, or form behavior without evidence. Report unresolved visual judgment as unverified; do not invent a defect or claim visual approval. |
| Broken in-page links or duplicate IDs | Add a missing ID to the existing, semantically correct target section or update the link to its clearly matching existing section; remove or rename a duplicate ID only when all references are unambiguous. | Do not point a link at a merely convenient but unrelated section. If the intended section is unclear, keep the check failed and request source/context or regenerate with an explicit section map. |

**Repair records and status**

For every candidate, record each attempted repair in the final `native-qa.json` `repair_history` section: triggering check IDs, measured problem, changed region, exact change, result (`APPLIED`, `NOT_NEEDED`, `FAILED`, or `BLOCKED`), before/after digest, evidence paths, and retest check IDs. Record a no-op as `NOT_NEEDED`; record an unsafe or unsupported fix as `BLOCKED`, not as success. Keep remaining failures and the final failure summary explicit. Do not create or publish a separate `repairs.json`.

Do not write `NOT_NEEDED` only because a check could not run. Use it only when no repairable defect was found in the checks that actually ran. Fix safe, independently verifiable defects before final QA-report publication; image visibility limitations do not alter native QA results.

**Mandatory retest rule:** After every repair pass, rerun all static/document checks that could be affected and the available native browser QA at 1440×900 desktop, 768×900 tablet, and 390×844 mobile against the changed final candidate. For changes to HTML, CSS, navigation, forms, layout, or CTA behavior, rerun all required native static and browser checks—not only the originally failing assertion. Capture new viewport and focused contact screenshots where required, update reports, recompute SHA-256, and invalidate prior QA results and screenshots until they are re-established for the new bytes. If no repair changed the file, record `NOT_NEEDED`; do not claim a retest was performed unless it actually ran.

### 6.4.2 Bounded candidate retries and slot selection

Generation is a slot-filling loop for exactly two pages: Forty and Story. Keep a candidate ledger at `evidence/candidate-ledger.json` and update it after every attempt, repair, retest, and continuation. Preserve all passing candidates and their evidence; retry only to fill a missing slot or replace a candidate that no longer qualifies. The authenticated skill session uses the smaller skill-mode limits below; do not apply the guest workflow's larger retry budget to skill runs.

**Attempt and continuation limits**

- Initial skill batch: generate one candidate per supported slot (Forty and Story), for at most 2 attempts.
- If a slot still fails a blocking gate after its repair and retest opportunity, allow one targeted regeneration for that slot. The skill retry batch is capped at 2 additional attempts, for a hard maximum of 4 generations.
- Continue from the saved skill ledger and retained delivery-safe candidates. Track delivery-safe slots separately from quality-PASS slots. Do not reset attempt numbering, repeat a delivered slot, or start an unbounded batch. The separate GitHub Actions workflow keeps its own 12-attempt initial and 12-attempt continuation limits; those apply only to workflow-mode records.
- Stop candidate generation immediately once both distinct supported slots have a delivery-safe candidate. Do not spend remaining attempts trying to turn a PARTIAL quality result into PASS; visual, experience, and cosmetic improvements can happen later.
- Count a candidate attempt when a new candidate generation is initiated for a slot. Repairs and retests belong to that attempt; they do not create a new candidate attempt. Record generation/setup failures too, with a failure status and summary.

**Ledger and pass-count rules**

Each ledger entry must include global attempt number, batch number and within-batch attempt, candidate ID/path, assigned slot/template/signature, quality status, delivery status (`VERIFIED` or `UNVERIFIED`), whether it qualifies as a quality PASS, failed check IDs, concise failure summary, repair/retest state, HTML digest, evidence paths, and whether it was retained or superseded. The ledger summary must include `execution_mode: "skill"`, `target_delivery_slots: 2`, the quality-PASS target (2, informational and nonblocking), initial/continuation limits, total attempts and attempts per batch, `delivered_count`, `delivered_slots`, `passing_count`, `passing_slots`, missing delivery slots, quality-incomplete slots, continuation eligibility/reason, and terminal status. The worker must set continuation ineligible once both delivery slots are verified, even when `passing_count` is below two.

A candidate counts as **delivered** when its latest HTML bytes pass the delivery-safety gate, are committed under the current lock, and their exact byte count/SHA-256 are verified. A candidate counts as a **quality PASS** only when its latest final QA record is PASS for that same digest and its rendered template signature matches its assigned slot. Track both counts independently. A safe PARTIAL candidate fills its delivery slot and must not be regenerated solely to chase quality PASS. Count distinct slots—not number of passing folders. Multiple attempts for one slot count as one delivered slot; retain the best/latest delivery-safe candidate and mark other attempts superseded. Never infer delivery or quality PASS from a prior digest.

**Slot assignment and retaining successes**

- Slots are fixed: 1 = Forty and 3 = Story. Slot 2 (Landed) is retired and unsupported. Assign each new attempt only to a slot missing a delivery-safe candidate. Among missing slots, prefer the least-attempted slot; break ties in stable slot order, rotating the tie-break start by global attempt number. Do not retry a slot already filled by a retained delivery-safe candidate unless that candidate is later invalidated or its evidence is found inconsistent. Quality-only failures do not make a delivery slot missing.
- Retain every delivery-safe candidate and its associated local QA and repair records across continuation. The validator Action creates and publishes the final evidence package; the worker does not assemble or retain a worker-generated package. Do not regenerate or overwrite a delivered candidate just to keep attempt numbering sequential. The final set must contain exactly one retained delivery-safe candidate from each slot; quality PASS is reported separately.
- If a delivery-safety defect requires regeneration, feed the next attempt the concrete blocker and relevant evidence. Preserve source facts, assigned template slot, and approved asset/contact constraints. Do not regenerate merely for a visual/experience quality finding or weaken QA criteria to manufacture a pass.
- After any repair, apply the automated-repair retest rules in §6.4.1. A failed retest keeps the attempt nonpassing and informs the next generation attempt.

**Failure and stopping behavior**

**Mandatory workaround-discovery ladder**

A documented fallback list is not an exhaustive list of every supported way to complete an operation. When the primary route and its named fallbacks fail, or the reference gives no fallback, do not stop at that error. While ownership and authorization remain valid:

1. Inspect the actual available connector/tool schemas and current runtime capabilities. Identify alternate supported read/write methods for the same authorized operation; do not assume a tool exists without checking its schema.
2. Try a different permitted route against the same pinned repository revision or authoritative source. For research, use another reliable source/provider. For retrieval, use another authorized API/content route. For transfer or processing, split work into smaller bounded units and verify each unit before continuing.
3. If the operation itself cannot proceed, preserve its last verified inputs/results and continue every independent required phase that does not depend on it. Record the exact failure, alternatives considered, attempts, and the next safe resume point.
4. Stop only when the remaining alternatives are unsupported, exhausted within their stated limits, unsafe, unauthorized, or would weaken a mandatory evidence/quality/integrity requirement. An account quota/reset window is not something to route around; leave production state untouched until a later authorized invocation.

A workaround changes the route or decomposition, never the acceptance criteria. Never invent tool capabilities, use another account/worker to evade a quota or lock, weaken a validator, fabricate evidence, or repeat non-idempotent writes without first reconciling their result.

For every unsuccessful attempt, record a concise actionable failure summary and preserve the original QA/repair evidence. Separate generation/tool/access failures from candidate-quality failures. Do not treat an access gate, sign-in requirement, quota cap, or service error as an HTML defect. Follow the runtime capability matrix and the workaround-discovery ladder above: after a momentary rate limit, continue safe read-only preparation and retry the minimal preflight within its three-attempt cap; never retry during an explicit account-quota reset window. A fresh scheduled invocation must perform a new current preflight instead of treating an earlier worker's error as current. If a quota prevents preflight, do not acquire a new lock or ask another worker to repair that attempt; leave the unclaimed assignment available. At the cap, return the retained candidates plus a clear list of missing slots and unresolved findings. If either supported candidate fails the delivery-safety gate, report the run as incomplete/failed—not as a completed two-candidate deliverable set—and do not substitute a different template. If both candidates pass delivery safety but one or more do not pass quality QA, set `delivered_count: 2`, retain both delivery slots, set the run/ledger terminal status to PARTIAL, publish a PARTIAL report and nonce, and do not mislabel them as quality PASS.


## Interrupted run without an accessible local directory

A missing prior local run directory is not by itself a reason to abandon an assigned job. Re-read the live assignment, job record, global lock, private results/evidence paths, and public signal from the current verified repository state. Resume only when the saved job and lock identities match and ownership is still valid. If the lock expired but the same job remains assigned, reclaim it only by the documented lock protocol using a fresh lock ID and a non-forced compare-and-swap update. Never reuse an expired lock ID, write under stale ownership, or change job status. Create a fresh local run-state checkpoint and recover verified remote artifacts by exact path and digest. If the assignment changed or ownership cannot be safely established, do not write; report the exact state and safe resume point.

## Durable worker failure events

Failure-event records are best-effort observability only. They are never part of the production success/failure gate and must never block, delay, reverse, or otherwise influence the worker's primary workflow. The original job outcome and original failure always remain authoritative. A PARTIAL result is a successful candidate delivery with outstanding quality findings; do not write a failure event solely because quality checks failed, were blocked, or remain unverified.

For a terminal BLOCKED or FAIL outcome caused by a delivery blocker, make one bounded, best-effort attempt to write a failure-event JSON record to the private hometownredesign/git-content-private repository on branch chatgpt-worker at:

private_automation/queue/generation/failure-events/<job-id>/<occurred-at>-<event-id>.json

Use a UTC timestamp in a filesystem-safe form and a fresh UUID for event_id. Never overwrite an earlier event. A retry or second distinct failure gets a new event ID, retaining the same job_id and adding related_event_id or retry_of_event_id when applicable. Do not commit routine successful lifecycle events under this failure-only path.

Each event is UTF-8 JSON with schema_version 1, event_id, event_type worker_failure, occurred_at_utc, provider chatgpt-worker, job_id, lock_id or null, assigned customer, result_slug or null, actual outcome, specific stage and stop_code, sanitized error type/message, last_successful_phase, artifact run_id/result_path, and source repository/branch/commit. Include a concise sanitized error, attempt count, and next safe action when available. Never include credentials, tokens, private keys, authentication headers, or unnecessary personal data.

The failure-event write is telemetry, not a prerequisite for stopping safely, lock fencing/cleanup, reporting the original outcome, or completing other authorized work. Use a unique append-only path and a create-only GitHub write operation. Do not read the current branch head or an existing file SHA just to prepare this telemetry write. Do not use update-in-place, branch rewrites, force pushes, or a read/modify/write loop. Do not perform a post-write read, blob lookup, branch-head lookup, SHA comparison, commit verification, or confirmation step. A successful create call's immediate response is sufficient.

If the create call errors, conflicts, times out, is unavailable, or its result is ambiguous, record the observed telemetry-write problem in the local checkpoint if possible and move on. Do not retry, poll, or wait for a SHA. If the tool requires a pre-existing-file SHA or branch-head confirmation for this create-only operation, abandon the telemetry write rather than adding those dependencies. Bound the attempt to the current runtime's supported call behavior.

Do not change assignment, job status, lock identity, lease, retry behavior, candidate/evidence publication, or the original outcome because telemetry succeeded or failed. Do not claim that an event was committed unless the create call returned success and a commit SHA. For PARTIAL, record the accurate delivery and quality outcome in native-qa.json and the local checkpoint; do not create a failure event solely for incomplete quality checks.

## Same-customer requeue

A deliberate requeue for a customer with a completed historical job must set both retry_of_job_id to the exact completed predecessor job ID and a nonempty requeue_reason describing the quality defect or requested regeneration. The dispatcher permits that queued record despite completed-customer suppression only when the referenced predecessor exists, is completed, and has the same normalized customer key. Ordinary duplicate intake records remain suppressed. Do not copy prior HTML or QA artifacts into the retry; it is a fresh Phase 1 generation assignment.
