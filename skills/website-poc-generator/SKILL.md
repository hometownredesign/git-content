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

Each file is a complete HTML5 document with all CSS in one embedded `<style>` element. Keep this standalone output format; do not emit HTML/CSS chunks, separate stylesheets, build steps, or shared runtime dependencies. Standalone candidate files must meet the source, design, asset, and ChatGPT-native QA requirements below.

## Inputs
Required: existing business website URL. If absent, ask only for the URL before proceeding.

Optional: business name when unclear; additional source URLs or user facts; output directory or naming preference. Reuse facts already provided in the conversation; do not ask the user to repeat them.

For queue work, follow the ordered worker lifecycle in [the generation worker contract](../../chatgpt_worker/GENERATION_WORKER_CONTRACT.md). The [single-lock protocol](references/worker-lock-protocol.md) is authoritative for assignment ownership, lock identity, lease, resume, reclaim, and fencing. The [evidence contract](references/evidence-contracts.md) is authoritative for candidate/QA-report publication, local QA artifacts, digests, retries, and nonce. The validator GitHub Action—not the worker—creates and publishes the final evidence package and manifest. A standalone skill run without queue context may omit queue identifiers.

## Workflow

Use the following compact sequence. Open linked references at the phase where they apply; do not load every detailed reference before preflight.

### 0. Preflight and execution profile

This is the run state machine: **refresh instructions → confirm assignment → preflight and verify the GitHub upload tool → acquire/resume lock → minimum candidate gate → publish candidate HTML checkpoint → available QA and bounded repairs → publish final PASS/PARTIAL QA report → nonce**. The validator GitHub Action then validates the committed inputs, creates the manifest, and publishes the evidence package before the existing verifier runs. The worker does not assemble or publish that package.

In queue mode, after confirming the assigned job but **before acquiring or replacing the global lock**, perform a fresh output/Python preflight and inspect the actual GitHub tool schema. Use the normal Python execution environment for file reads, byte hashing, and UTF-8 preparation. `python_user_visible.exec` is not a worker dependency or prerequisite; its unavailability must never stop or block a run when normal Python is available.

The publication route is `READY` only if the available `create_blob` action accepts a string `content` value with `encoding: "utf-8"` and `fetch_blob` can read back a created blob by SHA as UTF-8 text. If the action or field is absent, record the observed schema and stop before acquiring a new lock or generating production candidates. Do not seek a separate file bridge.

**Use one identical text-file upload path for all four publication files.** The three candidate HTML files are the proven reference implementation. Publish the final `native-qa.json` by repeating the same direct `mcp__GitHub__create_blob` call with the same argument shape, repository/account selection, UTF-8 encoding, immediate returned-SHA checkpoint, `mcp__GitHub__fetch_blob` read-back, and subsequent tree/commit/ref flow. Only the source/destination path and retained file content differ. Do not create a JSON-specific uploader, serializer, wrapper, or alternate GitHub API route. Do not parse and re-serialize the finalized QA report at upload time; validate it, save it once, then read and upload its exact saved bytes just like HTML.

For every file, read saved bytes, decode strict UTF-8, retain the complete decoded string, and verify `content.encode("utf-8") == raw_bytes`. Calculate byte count and SHA-256 from the original bytes. Record character count and UTF-8 byte count separately; never compare them as interchangeable measurements.

**Exact-content tool handoff is mandatory.** Keep the decoded content as one complete runtime value from Python preparation through the GitHub call. Pass that value unchanged as `create_blob.content` in one direct call. Do not route it through a printed preview, transcript excerpt, summary, manually copied text, reconstructed JSON object, field-by-field mapping, interpolation, concatenation, or any other intermediate representation. In particular, never rebuild `native-qa.json` from selected fields: upload the exact finalized file bytes, including every candidate result and improvement-log entry. If the runtime cannot carry the complete retained string into the tool argument without manual reconstruction or truncation, do not issue a partial call; report the handoff limitation and preserve the saved file for resumption.

Before the call, retain the expected Git blob SHA computed from the original bytes. Immediately pass the unchanged retained string as `create_blob.content` with `encoding: "utf-8"`; never manually transcribe, interpolate, concatenate, or reconstruct it from a preview. Use the same `prepare_utf8_blob_payload(path)` helper for each file when available; it prepares the payload but does not replace the direct GitHub call. After the call, compare the returned Git blob SHA with the expected Git blob SHA and read the blob back with `fetch_blob`. Both the returned SHA and exact read-back bytes/SHA-256 must match before using the blob in a tree. A mismatch means the handoff is not trustworthy: do not commit that blob; reload the original saved bytes and use the single corrected attempt defined in the evidence contract.

Use [the evidence contract](references/evidence-contracts.md) for the worker's two publication deliverables (candidate HTML and `native-qa.json`), exact-byte transfer, returned Git blob SHA handling, bounded retries, and nonce authorization. The Action owns all final evidence-package and manifest creation/publication.

Do not infer this invocation's capabilities from a prior worker's failure. If a momentary rate limit prevents the output preflight cell from running, continue read-only assignment checks and source research while respecting its retry interval, then rerun a fresh minimal output-canary cell up to the three-attempt limit in the runtime matrix. Do not acquire/replace a lock, generate candidates, or write production state until required preflight checks pass. If the service explicitly reports an account-quota reset window, do not retry during that window or acquire a lock; leave the assignment available for the normal scheduled workflow. Before source research, create a fresh writable output directory and perform one marker write/read/delete. Check Python, Playwright, and worker-installed native Chromium once using the explicit executable-path procedure in the runtime matrix; never launch Playwright's managed browser. In queue mode, follow [the single-lock workflow](references/worker-lock-protocol.md). For exact-byte upload, retries, and response handling, follow [the evidence contract](references/evidence-contracts.md); for handoff failures and same-run recovery, follow [the runtime matrix](references/chatgpt-runtime-capability-matrix.md). Perform only the in-session QA in [QA requirements](references/qa-requirements.md), using short, phase-specific Python cells. Validate QA code; distinguish harness errors from candidate failures; checkpoint results per candidate and viewport; and rerun affected checks against exact saved bytes after corrections. Do not fetch GitHub runner chunks, transfer repository scripts into Python Run, invoke workflow validators, or attempt the official 27-check suite. Test exact saved bytes at 1440×900 and 390×844; also measure contact layout at 768×900. Tie every QA result and any locally captured screenshot to the exact candidate SHA-256. Screenshots are local QA artifacts only; never upload them or treat them as worker publication deliverables. When a contact form exists, capture and inspect focused desktop and mobile contact screenshots. If QA capability is unavailable while storage is available, continue safe generation, record only dependent checks as BLOCKED, and publish a PARTIAL report plus nonce once all three candidates pass delivery safety and exact-byte publication is verified.


### Access failures: recover and continue

Do not treat a blocked website, unavailable Web Search tool, or failed remote-image load as an automatic stop for the run. Follow the bounded fallback in [source research and contact rules](references/source-research.md), record which routes were actually tried, and use only facts supported by the assignment or captured sources. Omit unknown services, locations, contact details, claims, and form fields; never fill gaps with guesses. A source URL or category fallback already allowed by the image policy remains usable when this runtime cannot fetch it; do not require `naturalWidth > 0`, pixel inspection, or a license check before generating. Image bytes, pixels, relevance, and resolution are informational and may remain UNVERIFIED; they do not block candidate generation or native QA. If no suitable source or approved fallback image exists, use full-bleed CSS/color treatments for the hero and visual panels; do not stretch a small image or substitute an unrelated photo. This image-free visual fallback is a complete candidate design, not a partial result or permission request. If an image is unavailable, classify screenshots as layout-only and continue all required checks, using section geometry and computed contrast for the CSS treatment.

Distinguish **continue-work limitations** from **hard stops**. An optional source or image route failing means record the limitation and continue. A transient Python/tool-service error uses the bounded recovery in the runtime matrix; do not abandon completed work or rerun the same failed request unchanged. A changed assignment, competing unexpired lock, or unavailable output storage blocks production writes. If verified inputs are too limited to write truthful business content, do not upload candidates. The candidate checkpoint is the primary delivery milestone. Once all three files pass the delivery-safety gate and are committed with verified bytes, finish the QA report with the actual outcome: `PASS` if every required quality check passes, otherwise `PARTIAL`. Publish the finalized report and send the nonce for either outcome. Visual, experience, browser, and non-safety static QA findings must remain visible but must not block delivery. Never send the nonce if the assignment/lock is stale, a candidate is missing or unsafe, source-grounded content or core contact actions are unsafe, or exact bytes/digests cannot be verified.

### Mandatory end-to-end completion and recovery

Candidate HTML publication is an intermediate checkpoint, not job completion.
Follow the authoritative end-to-end delivery state machine in
[the evidence contract](references/evidence-contracts.md). The required
sequence is candidate files committed and verified, final `native-qa.json`
finalized, QA report committed and verified, nonce sent, and verifier
completion confirmed by the authoritative job record.

**Do not stop after candidate publication.** A QA-report publication failure
must resume at QA publication; it must not trigger candidate regeneration,
selection of another customer, or a terminal PARTIAL/BLOCKED response while
the current lock is valid and a supported recovery route remains. Treat
PARTIAL as the QA quality classification, not as a reason to skip required
publication or handoff. A PARTIAL report is publishable and must proceed
through nonce authorization exactly like PASS when delivery-safety and
exact-byte gates pass.

For every required GitHub operation (candidate/QA blob, tree, commit, ref
update, and verification), checkpoint the last successful object and resume
from it. Distinguish local call-construction errors from issued API calls.
Rebuild a malformed call from saved bytes and make the corrected attempt;
for an API rejection, correct the observed cause and use the bounded API
recovery. Apply this to `native-qa.json` with the same rigor as candidate
files. Never discard verified blob SHAs or re-upload successful candidates
because a later step failed.

While ownership is valid, keep working through all safe, required phases.
If the invocation is interrupted by a hard runtime boundary, preserve the
checkpoint and let the next authorized invocation resume the same job after
revalidating assignment and lock. Do not acquire another customer's job.
Stop production writes immediately if ownership changes or expires.

After nonce publication, do not mutate queue state or inspect/manipulate
downstream Actions. Use bounded read-only checks of the authoritative job
record when available to distinguish `NONCE_SENT / AWAITING_VERIFIER` from
`VERIFIER_COMPLETED`. Never call the job complete before the verifier
confirms it. The final response must state the exact furthest verified phase.

### A failed step does not end the run

### Durable worker failure events

Failure-event records are **best-effort observability only**. They are never
part of the production success/failure gate and must never block, delay,
reverse, or otherwise influence the worker's primary workflow. The original
job outcome and original failure always remain authoritative. A `PARTIAL`
result is a successful candidate delivery with outstanding quality findings;
do not write a failure event solely because quality checks failed, were
blocked, or remain unverified.

For a terminal `BLOCKED` or `FAIL` outcome caused by a delivery blocker,
make one bounded, best-effort attempt to write a failure-event JSON record to
the private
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
  "outcome": "BLOCKED",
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

- The failure-event write is telemetry, not a prerequisite for stopping
  safely, performing normal lock-fencing/cleanup, returning the original
  outcome, or completing any other authorized work.
- Use a unique, append-only path and a create-only GitHub write operation.
  Do not read the current branch head or an existing file SHA just to prepare
  this telemetry write. Do not use update-in-place, branch rewrites, force
  pushes, or a read/modify/write loop.
- Do not perform a post-write read, blob lookup, branch-head lookup, SHA
  comparison, commit verification, or any other confirmation step. A
  successful create call's immediate response is sufficient for the local
  record; confirmation is not required.
- If the create call returns an error, conflicts, times out, is unavailable,
  or its result is ambiguous, record the observed telemetry-write problem in
  the local checkpoint if possible and move on. Do not retry, poll, or wait
  for a SHA. If the tool requires a pre-existing-file SHA or branch-head
  confirmation for this create-only operation, abandon the telemetry write
  rather than adding those dependencies.
- Bound the telemetry attempt. If it cannot complete promptly within the
  current runtime's supported call behavior, abandon it and continue. Never
  wait indefinitely for telemetry persistence.
- Do not change assignment, job status, lock identity, lease, retry behavior,
  candidate/evidence publication, or the original outcome because telemetry
  succeeded or failed.

If failure-event persistence fails, the worker must still finish safe
cleanup/recovery and report the original outcome. Do not claim that an event
was committed unless the create call returned success and a commit SHA; do not
seek a separate confirmation.

For a PARTIAL result, record the accurate delivery and quality outcome in
`native-qa.json` and the local checkpoint; do not create a failure event
solely for incomplete quality checks. For an unrecoverable BLOCKED or FAIL
delivery outcome, capture the classified failure before the best-effort
failure-event write. Telemetry must never interrupt remaining safe,
independent work authorized by the current assignment and lock.

The observability workflow can later ingest these JSON records by `job_id`
and event timestamp. Worker execution must never depend on the dashboard,
its schedule, successful report generation, or successful telemetry
persistence.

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
`PERSISTENT_RUNTIME_FAILURE`, or `PUBLICATION_TOOL_UNAVAILABLE`. Use the evidence contract for the `PUBLICATION_TOOL_UNAVAILABLE`
capability test and publication-specific stop evidence. A quota code requires
an actual service quota or reset message. A persistent runtime failure requires
the bounded recovery in the runtime matrix to have been used.
`NO_PRIOR_ARTIFACTS` is not a stop code; it requires `recovery_mode: FRESH`.

Record `publication_capability`, `recovery_mode`,
`candidate_generation_status`, `first_candidate_saved`, and `stop_code` in the
run checkpoint. If preflight passed, the lock is still current, a supported
publication route is available, and `candidate_generation_status` is
`NOT_RUN`, the finalization gate fails: continue the fresh run instead of
returning a terminal status. Once the minimum candidate gate passes, publish
the candidate checkpoint before full browser QA, using the exact ordering,
capability gate, per-file transfer procedure, retry rules, and failure
classification in [the evidence contract](references/evidence-contracts.md).
Do not proceed to QA or another phase while a returned complete payload is
awaiting its required GitHub blob call.

Treat the workflow as independently checkpointed phases, not one all-or-nothing
attempt. For each operational failure, follow that step's authoritative
recovery procedure. If the corrected retry also fails, mark only that step
`BLOCKED`, preserve the exact tool response and artifacts already completed,
and continue every remaining safe, independent task. Record the operation and
tool, whether a call was made, the exact response or exception, attempt count,
expected/returned identifiers when applicable, last successful checkpoint,
and next safe action. Do not describe an unissued call as a GitHub rejection.
Do not return a generic blocked report while QA, evidence preparation,
candidate delivery, or other authorized work remains possible.

If a lock expires, changes, or is replaced, stop production GitHub writes immediately. Continue only local checks, preservation of already-created local files, and reporting when the output directory remains available; do not acquire another customer's job or use an obsolete lock.
- A required safety gate is not skippable: before the output canary passes, on an explicit account-quota/reset message, without the current assigned job and owned lock, or when source facts cannot support truthful content, do not generate or write production artifacts. Continue allowed read-only work and deliver the resulting status/research; do not bypass the gate with another worker or executor.

The final response must include links to all deliverables that were actually saved, a per-phase status (`PASS`, `PARTIAL`, `BLOCKED`, or `NOT RUN`), and the exact operation/error for any incomplete step. “Partial” is a valid delivery; silently stopping is not. Never claim a remote upload, evidence validation, or completion that did not occur. The evidence contract defines the exact conditions for nonce authorization.

The skill lifecycle is 3 initial slot attempts plus at most 3 targeted retries, one per failed slot.

### 1. Establish verified business inputs

Follow [source research and contact rules](references/source-research.md) and [image policy](references/image-policy.md). Inventory source image references with discovered and canonical URLs, alt text, source page/section, and any dimensions encoded in a CDN rendition. Use canonical Wix original URLs in candidate HTML; do not embed image bytes. Image metadata can guide placement but does not verify unseen pixels. Preserve fact-level provenance and form fields, and never invent claims. Remote image retrieval, pixel review, image-relevance review, source resolution, and reuse-term verification are outside this skill's native QA; report them as UNVERIFIED without probing the known Wix limitation or asking for an external handoff.

### 2. Assign design directions and generate

Assess all three quality dimensions for every candidate: **functional
quality**, **visual quality**, and **experience quality**. They remain required
quality assessments, but their findings do not gate safe candidate delivery.
Record concise, truthful findings and preserve unresolved issues as PARTIAL.
The required outcome remains a usable, visually coherent, easy-to-follow
website; design and implementation techniques remain context-sensitive. Do
not impose the same animation, scroll effect, layout pattern, or interaction
on every business. Follow [the quality rubrics](references/design-system.md#visual-quality)
and [QA requirements](references/qa-requirements.md).

### Candidate templates and structure

Create exactly one candidate per fixed slot in order: Forty, Landed, Story. Read [template specifications](references/template-specifications.md) and [candidate design/generation guidance](references/design-system.md). Preserve each template's signature, use complete bundled assets as references, and do not carry demo filler into business output.

### Mobile navigation control

Provide an accessible, usable mobile navigation control when the design uses
collapsed navigation. It must be a real button with an accessible name,
accurate `aria-expanded` state, and a working open/close interaction. The
implementation may use any semantic DOM structure; do not require exactly
three direct child spans or a particular hamburger markup. If a mobile menu
cannot be implemented or tested, record the issue in QA and use PARTIAL when
the delivery-safety gate still passes.

### Contact-form controls

Mirror the source contact behavior from captured evidence. When a source form and its field schema are captured, preserve every identifiable non-upload field in order. If form presence is confirmed but its schema remains unavailable after one alternate read-only capture route, preserve any identifiable fields; if none are identifiable, omit the form and inquiry fields, use verified contact actions, and record the source-fidelity limitation without claiming full form parity. Do not invent controls. This alone does not block candidate generation, the provisional checkpoint, or otherwise passing executable native QA. **No candidate may offer file upload in any form.** Never include a file picker (`<input type="file">`), upload/attachment button, drop zone, or upload label; remove both the source file input and its associated visible label/control. Record each omitted source upload in candidate evidence (`reason: "POLICY_NO_FILE_UPLOAD"`, with source position and evidence locator); exclude it from required field parity and set `exact_full_form_parity: false` when any source control is excluded. Keep any reproduced form's no-op CTA and “nothing is sent or stored” disclosure. The blocking static check `no_file_upload_controls` must fail for any file input or remaining upload/attachment option or label anywhere in the candidate.

### 3. Minimum delivery-safety gate and candidate checkpoint

Before full QA, save and reread all three candidate HTML files. The worker's
hard gate is deliberately limited to safe, truthful delivery:

- Exactly three files exist: `candidate-forty.html`, `candidate-landed.html`,
  and `candidate-story.html`; each is a complete standalone UTF-8 HTML5
  document with an HTML document root.
- Each slot uses its assigned template's recognizable structural signature.
  The three files must be distinct and must not be generic copies with only
  changed titles or wording.
- Business content is source-grounded. Do not invent contact details,
  services, locations, testimonials, claims, or business facts.
- Core contact actions use verified destinations and work as represented.
  Do not add misleading, inert, or unsupported submission behavior.
- No file-upload control, attachment option, file picker, upload label, or
  drop zone exists. Forms must follow captured source evidence and use only
  safe, clearly disclosed non-submitting behavior.
- CSS is embedded; there are no required external stylesheets, scripts,
  build steps, sibling assets, or unresolved local file references.
- Required template/license attribution remains in source comments and is
  absent from visible page content.
- Compute exact byte count and SHA-256 for each saved file. Record the values
  and verify them again immediately before publication.

This gate is not a design-score gate. Exact palette-token matching, pixel-level
image/crop review, precise hero geometry, CTA contrast measurements, menu
implementation details, and visual polish are QA findings, not reasons to
withhold the three candidates. Keep the assigned template identities and basic
readability, but record any shortcomings for later improvement. Correct only
delivery-safety defects or obvious, inexpensive defects that can be fixed
without risking delivery. Do not enter long repair loops for cosmetic or
experience improvements.

Record the four per-candidate delivery checks required by the evidence
contract: truthful source-grounded content, safe core contact actions, no
unsafe forms/file uploads, and standalone HTML document integrity. Each must
be PASS before the final QA report and nonce can be published. Publish all
three candidates immediately after this gate; do not wait for full browser QA.

For queue publication, follow the exact ordering and transfer procedure in
[the evidence contract](references/evidence-contracts.md). That contract owns
upload, digest, retry, report, and nonce mechanics.

### 4. Full native QA, review, and repair

Apply [QA requirements](references/qa-requirements.md) to each candidate and exact final bytes. Run checks in bounded units and save concise results. A failure or timeout must not erase completed results. Record whether it was a candidate finding, harness error, or interrupted tool call, with candidate digest and viewport. Repair delivery-safety defects and obvious, low-risk defects; do not require repairing every visual, experience, or cosmetic finding. Avoid repeated or expensive repair loops. Record any repair and before/after digest, update the candidate publication under the current lock, and rerun checks affected by changed bytes. Unresolved quality findings are valid PARTIAL outcomes and must remain accurately reported. For every worker run, compile a structured top-level `improvement_log` array in `native-qa.json`: include each failed, blocked, unverified, or otherwise unmet quality check, not just a generic summary. Each entry must identify the candidate slot, category, severity, exact check, observed finding, status, and a concrete recommended adjustment. Include harness/runtime limitations separately from candidate defects so follow-up work does not "fix" a healthy candidate for an unavailable tool. Use an empty array only when no shortcomings remain (normally PASS).

Run only the native static and Chromium checks in [QA requirements](references/qa-requirements.md), against the exact final candidate bytes. Do not retrieve or execute the official workflow runner or produce a separate image-review request. Use canonical Wix original URLs in production HTML and retain discovered renditions as provenance. Do not replace unavailable remote images with unrelated or guessed assets. If they do not load, mark remote images as unavailable under the known runtime limitation and classify screenshots as layout-only; continue geometry, contrast, navigation, interaction, and static checks. If the harness throws, capture its exception type, concise message, candidate digest, viewport, check group, and last successful checkpoint. A harness failure is an incomplete check, not a candidate failure or PASS. Make at most one bounded corrected rerun when practical; otherwise preserve the finding as PARTIAL and continue delivery.

### 5. Publish the QA report and signal the verifier

Use [the evidence contract](references/evidence-contracts.md) as the sole
authority for the worker's candidate and QA-report publication, QA integrity
gate, exact-byte transfer, retry behavior, and nonce conditions. The worker
publishes only the three candidate HTML files and final `native-qa.json` to
the private results branch. The validator GitHub Action independently validates
those committed files, creates the manifest, and publishes the seven-day
evidence package. The worker must not upload screenshots, create sidecar
evidence files, assemble an archive, or publish anything to the evidence
package/`temp` path. The validator Action copies the complete QA report,
including `improvement_log`, into the private seven-day evidence package. Do not change the QA wire format locally.

Report the actual ChatGPT-native QA scope. `native_qa_status: PASS` means
all required quality checks passed. Use `PARTIAL` whenever the three candidates
pass delivery safety but any visual, experience, functional-quality, browser,
or other quality check fails, is blocked, or remains unverified. A PARTIAL
report is publishable and must trigger the validator after exact candidate
bytes and the final report are committed. Use `BLOCKED` only when candidate
delivery safety or exact-byte publication cannot be verified; do not use
BLOCKED merely because a quality check is unavailable.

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

The delivery task is complete when all three named files pass the delivery-safety gate, are committed with exact verified bytes, and a finalized PASS or PARTIAL QA report is committed and signaled. Any post-publication edit invalidates affected digests and requires updated publication metadata. Quality findings remain recorded for follow-up; they do not prevent PARTIAL delivery. Missing image pixels do not block delivery; record `image_content_status: UNVERIFIED` and do not claim image approval. Do not report or imply workflow/official-suite QA.

## Safe output rule

Standalone runs create local POC files only unless the user separately requests a repository write. A queue-worker invocation is authorized to publish only the three candidate HTML files and final `native-qa.json` to the private results path assigned to its current job and live `lock_id`, using the scheduled worker's GitHub integration. It must not publish screenshots or evidence-package files. The validator Action owns the evidence path/package. This publication does not deploy or overwrite a business website.
## Queue ownership

Use the single global lock procedure in
[`worker-lock-protocol.md`](references/worker-lock-protocol.md). Store its
`lock_id` in the local run checkpoint and preserve it through retries and
continuations. Workers may replace an expired lock for the same current
assignment with a fresh UUID through the atomic lock update; the verifier
removes the current lock after verified completion. Workers never clear or
extend a lock.


Exact-byte upload, retry, and response handling are defined in [the evidence contract](references/evidence-contracts.md); transient handoff recovery is defined in [the runtime matrix](references/chatgpt-runtime-capability-matrix.md). Worker runs must not pause, disable, or reschedule the recurring automation.
