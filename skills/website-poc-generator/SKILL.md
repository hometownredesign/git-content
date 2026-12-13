---
name: website-poc-generator
description: Generate three source-grounded standalone HTML website proof-of-concept pages for a small business and assess them with static checks and browser QA available in the active ChatGPT session.
---

# Website POC Generator

## Refresh instructions before queue work

At the start of every queued production invocation, before reading the inbox,
checking or acquiring a lock, creating a run directory, researching, or
generating anything, fetch the current branch-head copies of these files from
`hometownredesignsites/git-content`, branch `chatgpt-worker`:

- `skills/website-poc-generator/SKILL.md` (this skill)
- `chatgpt_worker/STAGGERED_DAILY_WORKER_TASK.md` (worker entrypoint)
- `chatgpt_worker/GENERATION_WORKER_CONTRACT.md`

Follow the fetched files instead of cached skill text, an installed older
copy, or saved task instructions that disagree with them. Read any linked
reference needed for the current phase from that same branch. Record the
branch and fetched commit SHA in the run checkpoint when the read route
exposes it. If files were fetched successfully but the route omits the commit
SHA, record that metadata limitation and the fetched blob SHAs; it does not
invalidate the instructions or block production. This per-run refresh
means skill changes take effect on the next worker invocation without sending
each account a separate update message. If none of the available GitHub read
routes can fetch the current files, do not begin production work or modify
queue state; report the exact failed read so the instructions can be refreshed.

## Invocation intent

Classify the current invocation before acting:

- **Scheduled production invocation:** When this skill is invoked by the user's
  enabled recurring `Website POC Worker` task, that scheduled invocation is
  authorization to process one live assigned job under this skill. Refresh
  instructions, inspect the current inbox and job, complete the required
  preflight and publication-capability check, acquire or resume the matching
  lock, and continue through the worker workflow. Do not stop after reporting
  that a job exists, and do not treat a previous message saying “no worker run
  launched” as a prohibition on this separate scheduled invocation.
- **Explicit run request:** A direct user request to run or resume the worker is
  authorization to process one live assigned job under this skill, subject to
  all preflight, lock, QA, and publication gates.
- **Queue lookup or task editing:** A user asking only whether a job exists,
  or asking to edit the recurring task's instructions or schedule, does not by
  itself start production work. For a queue lookup, report live state only. For
  task editing, change only the task configuration requested and do not read or
  mutate production queue state unless separately requested.

These boundaries apply to the current request, not to later scheduled
invocations. A previous queue lookup or task-editing response does not cancel
the enabled worker task. Conversely, the recurring task's authorization never
allows claiming a different job, bypassing a safety gate, or changing queue
completion or handoff state.

## Goal
Given an existing business website URL, create exactly three independent files:
- `candidate-forty.html`
- `candidate-landed.html`
- `candidate-story.html`

Each file is a complete HTML5 document with all CSS in one embedded `<style>` element. Keep this standalone output format; do not emit HTML/CSS chunks, separate stylesheets, build steps, or shared runtime dependencies. Standalone packaging must meet the source, design, evidence, asset, and ChatGPT-native QA requirements below.

## Inputs
Required: existing business website URL. If absent, ask only for the URL before proceeding.

Optional: business name when unclear; additional source URLs or user facts; output directory or naming preference. Reuse facts already provided in the conversation; do not ask the user to repeat them.

For queue work, follow the ordered worker lifecycle in [the generation worker contract](../../chatgpt_worker/GENERATION_WORKER_CONTRACT.md). The [single-lock protocol](references/worker-lock-protocol.md) is authoritative for assignment ownership, lock identity, lease, resume, reclaim, and fencing. The [evidence contract](references/evidence-contracts.md) is authoritative for candidate checkpointing, exact-byte publication, evidence, digests, retries, and nonce. A standalone skill run without queue context may omit queue identifiers.

## Workflow

Use the following compact sequence. Open linked references at the phase where they apply; do not load every detailed reference before preflight.

### 0. Preflight and execution profile

This is the run state machine: **refresh instructions → confirm assignment → preflight and verify the GitHub upload tool → acquire/resume lock → minimum candidate gate → attempt all candidate blob uploads → full QA → publish evidence → nonce**. Do not skip or reorder a gate.

In queue mode, after confirming the assigned job but **before acquiring or replacing the global lock**, perform a fresh output/Python preflight and inspect the actual GitHub tool schema. The publication route is `READY` only if the available `create_blob` action accepts base64 `content`. If the action or field is absent, record the observed schema and stop before acquiring a new lock or generating production candidates. If the route is available, do not seek a separate file bridge: Python reads the saved file and its returned base64 string is the GitHub call argument. Before handoff, verify the encoded length against the raw byte count and round-trip-decode the payload to the same bytes; pass the payload as the unchanged structured `content` value, never by manual transcription or source-code string reconstruction.

Use [the evidence contract](references/evidence-contracts.md) for candidate and evidence publication, exact-byte transfer, returned Git blob SHA handling, bounded retries, and nonce authorization. Do not restate or improvise those mechanics here; the evidence contract is the sole detailed authority.

Do not infer this invocation's capabilities from a prior worker's failure. If a momentary rate limit prevents the output preflight cell from running, continue read-only assignment checks and source research while respecting its retry interval, then rerun a fresh minimal output-canary cell up to the three-attempt limit in the runtime matrix. Do not acquire/replace a lock, generate candidates, or write production state until required preflight checks pass. If the service explicitly reports an account-quota reset window, do not retry during that window or acquire a lock; leave the assignment available for the normal scheduled workflow. Before source research, create a fresh writable output directory and perform one marker write/read/delete. Check Python, Playwright, and worker-installed native Chromium once using the explicit executable-path procedure in the runtime matrix; never launch Playwright's managed browser. In queue mode, follow [the single-lock workflow](references/worker-lock-protocol.md). For exact-byte upload, retries, and response handling, follow [the evidence contract](references/evidence-contracts.md); for handoff failures and same-run recovery, follow [the runtime matrix](references/chatgpt-runtime-capability-matrix.md). Perform only the in-session QA in [QA requirements](references/qa-requirements.md), using short, phase-specific Python cells. Validate QA code; distinguish harness errors from candidate failures; checkpoint results per candidate and viewport; and rerun affected checks against exact saved bytes after corrections. Do not fetch GitHub runner chunks, transfer repository scripts into Python Run, invoke workflow validators, or attempt the official 27-check suite. Test exact saved bytes at 1440×900 and 390×844; also measure contact layout at 768×900. Tie every result and screenshot to its SHA-256. When a contact form exists, capture and inspect focused desktop and mobile contact screenshots. If QA capability is unavailable while storage is available, continue safe generation and report only dependent checks as BLOCKED.


### Access failures: recover and continue

Do not treat a blocked website, unavailable Web Search tool, or failed remote-image load as an automatic stop for the run. Follow the bounded fallback in [source research and contact rules](references/source-research.md), record which routes were actually tried, and use only facts supported by the assignment or captured sources. Omit unknown services, locations, contact details, claims, and form fields; never fill gaps with guesses. A source URL or category fallback already allowed by the image policy remains usable when this runtime cannot fetch it; do not require `naturalWidth > 0`, pixel inspection, or a license check before generating. Image bytes, pixels, relevance, and resolution are informational and may remain UNVERIFIED; they do not block candidate generation or native QA. If no suitable source or approved fallback image exists, use full-bleed CSS/color treatments for the hero and visual panels; do not stretch a small image or substitute an unrelated photo. This image-free visual fallback is a complete candidate design, not a partial result or permission request. If an image is unavailable, classify screenshots as layout-only and continue all required checks, using section geometry and computed contrast for the CSS treatment.

Distinguish **continue-work limitations** from **hard stops**. An optional source or image route failing means record the limitation and continue. A transient Python/tool-service error uses the bounded recovery in the runtime matrix; do not abandon completed work or rerun the same failed request unchanged. A changed assignment, competing unexpired lock, or unavailable output storage blocks production writes. If verified inputs are too limited to write truthful business content, do not upload candidates. A provisional private candidate checkpoint is allowed only after the minimum pre-upload gate below; it is not QA approval, release, or completion. If full QA is unavailable or remains incomplete, leave `native_qa_status` accurate and withhold the evidence package and public nonce. Never signal or complete a job unless the current assignment is valid and full `native_qa_status` is `PASS`.

### A failed step does not end the run

### Durable failure events and notification ordering

Failure-event and notification-result records are **best-effort observability
only**. They are never part of the production success/failure gate and must
never block, delay, reverse, or otherwise influence the worker's primary
workflow. The original job outcome and original failure always remain
authoritative.

For a terminal `PARTIAL`, `BLOCKED`, or `FAIL` outcome, make one bounded,
best-effort attempt to write a failure-event JSON record to the private
`hometownredesignsites/git-content-private` repository on branch
`chatgpt-worker`:

`private_automation/queue/generation/failure-events/<job-id>/<occurred-at>-<event-id>.json`

Use a UTC timestamp in a filesystem-safe form and a fresh UUID for
`event_id`. Never overwrite an earlier event. A retry or second distinct
failure gets a new event ID, retaining the same `job_id` and adding
`related_event_id` or `retry_of_event_id` when applicable. Do not commit
routine successful lifecycle events under this failure-only path.

Each event should be valid UTF-8 JSON with at least this schema:

```json
{
  "schema_version": 1,
  "event_id": "<uuid>",
  "event_type": "worker_failure",
  "occurred_at_utc": "<ISO-8601 UTC timestamp>",
  "provider": "chatgpt-worker",
  "job_id": "<live-job-id>",
  "lock_id": "<current-lock-id-or-null>",
  "customer": "<assigned customer name>",
  "result_slug": "<result slug or null>",
  "outcome": "PARTIAL",
  "stage": "<specific failed phase>",
  "stop_code": "<specific stop code or null>",
  "error": {
    "type": "<exception or failure category>",
    "message": "<concise sanitized explanation>"
  },
  "last_successful_phase": "<phase or null>",
  "artifacts": {
    "run_id": "<run id or null>",
    "result_path": "<private result path or null>"
  },
  "notification": {
    "channel": "email",
    "attempted": false,
    "sent": false
  },
  "source": {
    "repository": "hometownredesignsites/git-content",
    "branch": "chatgpt-worker",
    "commit": "<worker instruction/source commit when known>"
  }
}
```

Set `outcome` to the actual terminal classification. Use a `stage` that
identifies the real failed phase. Include a concise sanitized error, attempt
count, and next safe action when available. Never include credentials, access
tokens, private keys, authentication headers, or unnecessary personal data.

**Non-blocking write rules (mandatory):**

- The failure-event write is telemetry, not a prerequisite for sending email,
  stopping safely, releasing/fencing a lock through the normal protocol,
  returning the original outcome, or completing any other authorized work.
- Use a unique, append-only path and a create-only GitHub write operation.
  Do not read the current branch head or existing file SHA just to prepare this
  telemetry write. Do not use update-in-place, branch rewrites, force pushes,
  or a read/modify/write loop.
- Do not perform a post-write read, blob lookup, branch-head lookup, SHA
  comparison, commit verification, or any other confirmation step. A
  successful create call's immediate response is sufficient for the local
  record; confirmation is not required.
- If the create call returns an error, conflicts, times out, is unavailable,
  or its result is ambiguous, record the observed telemetry-write problem in
  the local checkpoint if possible and move on. Do not retry, poll, wait for
  a SHA, or turn the telemetry problem into a worker failure. If the tool
  requires a pre-existing-file SHA or branch-head confirmation for this
  create-only operation, abandon the telemetry write rather than adding
  those dependencies.
- Bound the telemetry attempt. If it cannot complete promptly within the
  current runtime's supported call behavior, abandon it and continue. Never
  wait indefinitely for telemetry persistence.
- Do not change assignment, job status, lock identity, lease, retry behavior,
  candidate/evidence publication, or the original outcome because telemetry
  succeeded or failed.

Attempt the existing email notification independently according to the
worker's normal notification rules. Do not make email contingent on a
failure-event commit succeeding. After the email attempt, make a separate
best-effort create-only write for its append-only result at:

`private_automation/queue/generation/notification-events/<job-id>/<occurred-at>-<event-id>.json`

The notification-result record should include `schema_version: 1`, a fresh
`event_id`, `event_type: "notification_result"`, `occurred_at_utc`,
`job_id`, `failure_event_id` (when known), `channel: "email"`,
`attempted: true`, `sent: true|false`, and a sanitized `error` object
or `null`. If email succeeds, set `sent: true`; if it fails, set
`sent: false` and include the sanitized delivery error. If recording this
result fails, do not retry email solely to make its telemetry record succeed.

If failure-event persistence fails, the worker must still attempt the email
notification when the normal workflow calls for one and must still finish
safe cleanup/recovery and report the original outcome. If notification-result
persistence fails, the same rule applies. Do not claim either event was
committed unless the corresponding create call returned success and a commit
SHA; do not seek a separate confirmation.

For a partial result, capture the accurate partial outcome and last successful
phase before attempting the failure-event write. For an unrecoverable failure,
capture the classified failure. In both cases, telemetry attempts must not
interrupt remaining safe, independent work authorized by the current
assignment and lock. Recording a failure is not permission to abandon
remaining candidate, QA, or publication work.

The observability workflow can later ingest these JSON records by `job_id`
and event timestamp. Worker execution must never depend on the dashboard,
its schedule, mailbox access, successful report generation, or successful
telemetry persistence.

### Post-lock progress gate

In queue mode, once the fresh output preflight passes and this invocation owns
or validly resumes the lock for the live assignment, the worker must enter a
production run and make forward progress. Loss of a previous runtime's local
directory, missing candidate files, or absence of a saved checkpoint is a
recovery branch, not a stop condition. Set `recovery_mode` to `RESUME` only
when exact prior artifacts are accessible and rehashed; otherwise set it to
`FRESH`, create a new run ID and output directory, and generate candidates
from the current verified business facts under the same job and lock. Do not
reuse old paths, hashes, or QA results.

Before returning a terminal `PARTIAL` or `BLOCKED` report, the worker must
either have attempted candidate generation or record one of these concrete
stop codes with the observed evidence and last successful phase:
`ASSIGNMENT_CHANGED`, `LOCK_LOST_OR_EXPIRED`, `OUTPUT_STORAGE_FAILED`,
`EXPLICIT_SERVICE_QUOTA`, `INSUFFICIENT_VERIFIED_FACTS`, or
`PERSISTENT_RUNTIME_FAILURE`, or `PUBLICATION_TOOL_UNAVAILABLE`. The last code
is permitted only when the current tool inventory/schema was inspected and
neither a `create_blob` content field nor an already-authorized file-backed
bridge exists; it must never stand in for an unattempted call when a supported
route exists. A quota code requires an actual service quota or reset message.
A persistent runtime failure requires the bounded recovery in the runtime
matrix to have been used. `NO_PRIOR_ARTIFACTS` is not a stop code; it requires
`recovery_mode: FRESH`.

Record `publication_capability`, `recovery_mode`,
`candidate_generation_status`, `first_candidate_saved`, and `stop_code` in the
run checkpoint. If preflight passed, the lock is still current, a supported
publication route is available, and `candidate_generation_status` is
`NOT_RUN`, the finalization gate fails: continue the fresh run instead of
returning a terminal status. Once the minimum candidate gate passes, candidate publication is the next
required phase, before full browser QA. For every saved candidate, while the
live assignment and lock still authorize writes and the inspected `create_blob`
schema accepts base64 `content`, perform the per-file raw-byte read and
base64-payload preparation in the evidence contract. Verify the file's byte
count and SHA-256 from those same bytes. When the complete payload is returned,
the very next operation must be the actual `create_blob` call using that exact
string as `content` and `encoding: base64`; do not pause for QA, packaging,
status reporting, or another operation. Process all three candidates and
record each returned blob SHA and response before proceeding.

If a local Python/JavaScript/tool-wrapper syntax or argument-construction error occurs before the GitHub action is invoked, classify it as `CALL_CONSTRUCTION_ERROR`, not a GitHub API failure. Correct the construction and immediately issue the actual call with the same complete payload; do not stop the run or skip the remaining candidates. If the payload was lost, regenerate it from the exact saved raw bytes, then call GitHub immediately. A construction error does not consume the GitHub API retry for an actual API error. After one corrected construction attempt still fails, record both exact errors and mark only that file blocked; continue every remaining safe candidate and QA operation.

A missing payload does not excuse an unissued blob call: the worker must first
attempt the per-file payload-preparation operation and use its bounded recovery
if it errors or returns incomplete output. A terminal report marking a
candidate `NOT ATTEMPTED` fails the publication gate whenever its saved file
exists, the assignment and lock authorize writes, and the supported
`create_blob` content field is available—even if payload preparation was
never attempted. Only an observed per-file preparation failure after the
required recovery, or a concrete hard stop that prevents writes (such as a
changed assignment, lost/expired lock, output-storage failure, persistent
runtime failure after bounded recovery, or explicit service quota), can justify
an unissued call. Record the exact operation, tool response, attempts, last
successful phase, and next safe action. A generic claim that no file bridge is
available does not satisfy the gate. Never bypass truthfulness, QA, lock,
quota, or publication requirements to satisfy this progress gate.

Treat the workflow as independently checkpointed phases, not one all-or-nothing attempt. For each operational failure, follow that step's bounded retry rule. If the corrected retry also fails, mark only that step `BLOCKED`, preserve the exact tool response and artifacts already completed, and continue every remaining safe, independent task. A blocked status must be backed by an observed failure: record the operation and tool, whether a call was made, the exact response or exception, attempt count, expected/returned identifiers when applicable, last successful checkpoint, and next safe action. If the call could not be formed or invoked, mark it `NOT ATTEMPTED` only with the exact observed interface response or capability evidence; a missing shared path is not enough when `content` is available. Do not describe an unissued call as a GitHub rejection. Generic statements such as “transfer failed,” “tool unavailable,” or “could not publish” are not sufficient. Do not return a generic “blocked” report while QA, evidence preparation, candidate delivery, or other authorized work remains possible.

For candidate/evidence blob handling, per-file retry limits, branch-update recovery, and independent completion of safe publication stages, follow [the evidence contract](references/evidence-contracts.md). Do not duplicate its upload state machine here.

If a lock expires, changes, or is replaced, stop production GitHub writes immediately. Continue only local checks, packaging, and reporting on already-created files when the output directory remains available; do not acquire another customer's job or use an obsolete lock.
- A required safety gate is not skippable: before the output canary passes, on an explicit account-quota/reset message, without the current assigned job and owned lock, or when source facts cannot support truthful content, do not generate or write production artifacts. Continue allowed read-only work and deliver the resulting status/research; do not bypass the gate with another worker or executor.

The final response must include links to all deliverables that were actually saved, a per-phase status (`PASS`, `PARTIAL`, `BLOCKED`, or `NOT RUN`), and the exact operation/error for any incomplete step. “Partial” is a valid delivery; silently stopping is not. Never claim a remote upload, evidence validation, or completion that did not occur. The evidence contract defines the exact conditions for nonce authorization.

The skill lifecycle is 3 initial slot attempts plus at most 3 targeted retries, one per failed slot.

### 1. Establish verified business inputs

Follow [source research and contact rules](references/source-research.md) and [image policy](references/image-policy.md). Inventory source image references with discovered and canonical URLs, alt text, source page/section, and any dimensions encoded in a CDN rendition. Use canonical Wix original URLs in candidate HTML; do not embed image bytes. Image metadata can guide placement but does not verify unseen pixels. Preserve fact-level provenance and form fields, and never invent claims. Remote image retrieval, pixel review, image-relevance review, source resolution, and reuse-term verification are outside this skill's native QA; report them as UNVERIFIED without probing the known Wix limitation or asking for an external handoff.

### 2. Assign design directions and generate

Create exactly one candidate per fixed slot in order: Forty, Landed, Story. Read [template specifications](references/template-specifications.md) and [candidate design/generation guidance](references/design-system.md). Preserve each template's signature, use complete bundled assets as references, and do not carry demo filler into business output.

### Mobile navigation control

Every candidate with responsive navigation must use one real `<button type="button">` menu control with a valid `aria-controls` reference to the mobile `<nav>`, `aria-expanded="false"` initially, and an accessible name such as `aria-label="Open navigation"`. Its three visible hamburger bars must be three direct child spans, each marked `aria-hidden="true"`; use this structure because the in-session Chromium check locates and measures exactly those three spans:

```html
<button type="button" class="menu-toggle" aria-controls="primary-menu"
        aria-expanded="false" aria-label="Open navigation">
  <span aria-hidden="true"></span>
  <span aria-hidden="true"></span>
  <span aria-hidden="true"></span>
</button>
```

The click handler must keep `aria-expanded` and mobile-nav visibility in sync, open on Enter/Space, close on Escape, and return focus to the menu button after Escape. Give the button a visible `:focus-visible` indicator and make the bars at least 10px wide and 1px high. Do not use two bars, nested bar spans, or CSS pseudo-elements in place of the three measured spans. Run both the static hamburger check and browser interaction checks on the exact final HTML.

### CTA contrast and hero coverage

Treat both requirements as hard, blocking rules on the exact final HTML at desktop and mobile viewports:

- Every visible CTA must have measured text contrast of at least **4.5:1** against its rendered background. This includes the **Contact** CTA in the header/navigation, even when it is styled as a nav link rather than a button. On a light surface use dark text; use white text only on a sufficiently dark fill. Do not infer contrast from the assigned palette—use the browser's computed colors and fail when the background cannot be measured reliably.
- The **Landed** `#banner` hero must cover the complete hero rectangle at both desktop and mobile sizes, within the runner's 2 CSS pixel edge tolerance. When a photo is used, its media layer must fill the hero and use an intentional `cover` crop. When no suitable photo is available, use a full-bleed CSS color/gradient treatment; the hero background must fill the rectangle. A partial-width photo or uncovered band fails. Rerun the geometry check after any repair.

### Contact-form controls

Mirror the source contact behavior from captured evidence. When a source form and its field schema are captured, preserve every identifiable non-upload field in order. If form presence is confirmed but its schema remains unavailable after one alternate read-only capture route, preserve any identifiable fields; if none are identifiable, omit the form and inquiry fields, use verified contact actions, and record the source-fidelity limitation without claiming full form parity. Do not invent controls. This alone does not block candidate generation, the provisional checkpoint, or otherwise passing executable native QA. **No candidate may offer file upload in any form.** Never include a file picker (`<input type="file">`), upload/attachment button, drop zone, or upload label; remove both the source file input and its associated visible label/control. Record each omitted source upload in candidate evidence (`reason: "POLICY_NO_FILE_UPLOAD"`, with source position and evidence locator); exclude it from required field parity and set `exact_full_form_parity: false` when any source control is excluded. Keep any reproduced form's no-op CTA and “nothing is sent or stored” disclosure. The blocking static check `no_file_upload_controls` must fail for any file input or remaining upload/attachment option or label anywhere in the candidate.

### 3. Minimum pre-upload QA and candidate checkpoint

Before the full browser QA, save and reread all three candidate HTML files, then pass this exact-byte minimum pre-upload gate. **Do not publish a provisional checkpoint unless every item passes.**

- The files are exactly `candidate-forty.html`, `candidate-landed.html`, and `candidate-story.html`; each is a complete standalone HTML document.
- Compute byte count and SHA-256 for each saved file. The three SHA-256 values must be pairwise distinct. If any two match, treat this as a generation error and correct the affected candidate before upload.
- Verify each file against its assigned template's structural signature in [template specifications](references/template-specifications.md): Forty uses the image-tile layout; Landed uses the alternating spotlight layout; Story uses the divided editorial panels and gallery/items layout. Check the required markers and layout-specific sections, not just the filename, title, or a shared generic page shell. Reject a candidate that has another slot's signature or only superficial slot-specific wording.
- Verify all nine CSS root palette tokens against that slot's exact palette in the template specifications, and confirm the required palette tokens are used in the stylesheet. A shared palette across slots or any wrong token value fails the gate.
- Verify each candidate contains the required HTML5 UP attribution/license comments in both the HTML and embedded CSS source, with the correct template name, official URL, CC BY 3.0 license reference, and modification notice. The attribution must remain comments, not visible page copy.
- Confirm there are no template placeholders/demo copy, unsupported business claims, or invented contact details; CSS and JavaScript are inline with no required external stylesheet, script, build step, sibling asset, or unresolved local file reference; policy-approved source image URLs may remain remote; no file-upload or attachment control exists; and every form is inert with the required no-send disclosure.

Correct any failed item and rerun the entire gate against the exact saved bytes. Record each candidate's byte count, SHA-256, assigned signature, palette result, attribution result, and gate status in the run checkpoint. Only after all three pass may the worker publish them as the provisional checkpoint. This gate is intentionally stricter than basic HTML rendering: a browser rendering successfully does not establish that the three required designs are distinct or correctly assigned.

For queue publication, follow the exact ordering and transfer procedure in [the evidence contract](references/evidence-contracts.md). The minimum candidate gate above remains this skill's responsibility; do not duplicate upload, digest, or retry mechanics here.

### 4. Full native QA, review, and repair

Apply [QA requirements](references/qa-requirements.md) to each candidate and exact final bytes. Run checks in bounded units—one candidate and one viewport/check group per Python cell where practical—and save the result and checkpoint immediately after each unit. A failure or timeout for one candidate/viewport must not erase previously saved results. Record whether it was a candidate check failure, harness error, or interrupted tool call, with the candidate digest and viewport. Repair every safe, independently verifiable native QA failure before packaging, even when image pixels are unavailable. A request to preserve candidate HTML means keep its verified content and design intact; it does not prohibit a narrow repair that QA proves necessary. Do not stop or ask for permission merely because a repair changes bytes. Apply only bounded repairs and slot-specific retries as defined in [recovery procedures](references/recovery-procedures.md). Record the before/after digest, update the provisional candidate publication under the current lock, and rerun all required static and browser checks for changed bytes. Update the evidence and manifest to match the repaired final candidates before signaling.

Run only the native static and Chromium checks in [QA requirements](references/qa-requirements.md), against the exact final candidate bytes. Do not retrieve or execute the official workflow runner or produce a separate image-review request. Use canonical Wix original URLs in production HTML and retain discovered renditions as provenance. Do not replace unavailable remote images with unrelated or guessed assets. If they do not load, mark remote images as unavailable under the known runtime limitation and classify screenshots as layout-only; continue geometry, contrast, navigation, interaction, and static checks. If the harness throws, capture its exception type, message, traceback, candidate digest, viewport, check group, and last successful checkpoint. Correct and smoke-test the harness before one bounded rerun of the affected checks; never label a harness exception as a candidate failure or PASS, and never replay the same failing cell unchanged.

### 5. Package evidence and decide completion

Use [the evidence contract](references/evidence-contracts.md) as the sole
authority for the composite QA report, manifest shape, evidence integrity
gate, exact-byte upload procedure, seven-day retention, retry behavior, and
nonce conditions. The required QA fields and candidate results must match
that contract exactly. Do not create sidecar evidence files or change the
wire format locally.

Report the actual ChatGPT-native QA scope. `native_qa_status: PASS` means the
exact final files passed every required static and executable browser check in
this skill; it does not claim image pixels were reviewed. If browser capability
is unavailable, use `PARTIAL` when static checks pass and rendered checks are
blocked. Use `BLOCKED` only when exact candidate bytes or basic QA execution
are unavailable; use `FAIL` for an executed required check that remains
failed.

### 6. Save and report

Save the three standalone HTML candidates and local run checkpoint in the run
output directory. Preserve the live assignment's job ID and current lock ID.
Never select or claim another job. For queue work, the evidence contract owns
the publication sequence and the public signal; the public verifier owns job
completion and lock/inbox cleanup. Stop after the signal update. Report the
actual QA result, published paths, local-only deliverables, and exact blockers.
Do not inspect Actions, update queue completion state, promote, deploy, or
perform the `content-post` handoff.

## Completion gate

The task is complete for this skill when all three named files exist, are independent standalone HTML documents, and pass the ChatGPT-native static and available desktop, tablet contact-layout, and mobile Chromium checks against their exact final digests. Any post-QA edit invalidates affected results until rerun. Missing image pixels do not block this result; record `image_content_status: UNVERIFIED` and do not claim image approval. If browser QA is unavailable, deliver the files with a `PARTIAL` result and identify the unavailable checks. Do not report or imply workflow/official-suite QA.

## Safe output rule

Standalone runs create local POC files only unless the user separately requests a repository write. A queue-worker invocation is authorized to publish only to the private results and evidence paths assigned to its current job and live `lock_id`, using the scheduled worker's GitHub integration. This publication stores candidate artifacts; it does not deploy or overwrite a business website.
## Queue ownership

Use the single global lock procedure in
[`worker-lock-protocol.md`](references/worker-lock-protocol.md). Store its
`lock_id` in the local run checkpoint and preserve it through retries and
continuations. Workers may replace an expired lock for the same current
assignment with a fresh UUID through the atomic lock update; the verifier
removes the current lock after verified completion. Workers never clear or
extend a lock.


Exact-byte upload, retry, and response handling are defined in [the evidence contract](references/evidence-contracts.md); transient handoff recovery is defined in [the runtime matrix](references/chatgpt-runtime-capability-matrix.md). Worker runs must not pause, disable, or reschedule the recurring automation.
