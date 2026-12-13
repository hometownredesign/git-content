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

The queue lifecycle is: **refresh instructions → confirm assignment → verify candidate-publication capability and the GitHub Actions QA finalizer → acquire/resume lock → generate and safety-check candidates → publish the three candidate HTML files → GitHub Actions retrieves and verifies the exact committed candidate bytes, runs authoritative QA, generates and commits `native-qa.json` beside the candidates → worker verifies the Action result → nonce → existing verifier**.

The worker publishes exactly three candidate HTML files. It does **not** upload, create, serialize, reconstruct, or commit `native-qa.json`. The QA-finalizer GitHub Action is the sole author and publisher of the final report. This removes the unsupported Python-to-GitHub report handoff: the Action reads the exact candidate blobs from the private results repository and performs its own byte, digest, static, parser, browser, viewport, interaction, and report-generation work in its own runner.

Before acquiring or replacing the global lock, inspect the actual candidate-publication tool schema and confirm the required GitHub Actions QA-finalizer workflow is present, enabled, and configured for the private results repository/branch. The finalizer must be triggered automatically by the candidate checkpoint commit (or an explicitly documented equivalent), have authorized read/write access to the private results branch and read access to the live queue/lock records, and be able to run the required Node/HTML parser/Playwright/Chromium checks. Record the exact workflow path, trigger, permissions, and observed capability in the local run checkpoint. If the workflow is absent, disabled, lacks permissions, or cannot be inspected, stop before acquiring/replacing a lock or generating production candidates. Do not pretend the existing post-nonce evidence validator is the QA finalizer; it runs later and cannot create the prerequisite report.

The candidate publication route remains subject to the actual invocation's inspected GitHub tool schema and the evidence contract. Do not infer tool arguments from an older session. Preserve exact candidate bytes and verify returned Git blob IDs/read-back before creating the candidate checkpoint commit. The prior `create_blob` schema discrepancy must be resolved by an actually supported candidate-publication call shape; do not invent or silently omit required arguments.

After candidate publication, do not attempt to transfer Python variables, report strings, local files, Library files, transcript output, or manually reconstructed JSON into a GitHub connector call. Do not use `create_blob`, `create_file`, or the Contents API to publish the final QA report. Do not call a workflow-dispatch tool unless its exact schema is actually exposed and the finalizer contract explicitly requires it. The candidate commit is the finalizer's input and automatic trigger.

The QA finalizer must:
- Read the live assigned job and current lock from the authoritative private queue records; reject stale, expired, mismatched, or superseded ownership.
- Resolve the candidate checkpoint commit and exact lock-scoped directory from the live assignment/lock, not from a worker-supplied guessed path.
- Retrieve all three candidate blobs directly from GitHub, verify their Git blob IDs, byte counts, SHA-256 values, UTF-8 validity, and standalone HTML structure, and bind every QA result to those exact digests.
- Run the authoritative static/parser and browser QA against the retrieved exact files at 1440×900, 768×900, and 390×844, including applicable functional/contact interactions, visual checks, and experience/usability checks. Use the same actual browser-rendered files for all measurements; do not rebuild or normalize candidate HTML.
- Generate `native-qa.json` itself from verified candidate bytes, live job/lock metadata, and checks actually executed. Include the complete candidate results, source-grounding/contact-safety findings it can independently establish, and an actionable `improvement_log` for every failed, blocked, or unverified quality finding. If a check cannot be performed, record BLOCKED/UNVERIFIED; never infer PASS.
- Set `native_qa_status` to PASS only when all required checks pass; otherwise use PARTIAL when delivery safety passes, or FAIL/BLOCKED when a delivery-safety or ownership gate fails.
- Compute the report byte count, SHA-256, and Git blob SHA from the final report bytes inside the Action runner. Commit `native-qa.json` into the same lock-scoped directory as the three candidate HTML files, preserving the candidate blobs unchanged.
- Re-read the committed report and all three candidate blobs and independently verify exact bytes, hashes, report schema, job/lock identity, candidate references, and the improvement log before marking QA publication verified.
- Revalidate lock ownership immediately before committing. If ownership changed or expired, do not write under the old lock; leave the candidate checkpoint intact and let the next authorized worker reclaim and trigger a new finalization for the new lock-scoped path.

The worker waits for the finalizer associated with the candidate checkpoint commit and inspects its run/result through supported read-only GitHub Actions interfaces. Do not send the nonce until the Action has committed and independently verified `native-qa.json` alongside the three candidates. The existing post-nonce validator remains responsible for manifest/evidence-package creation and the existing verifier handoff; it does not replace the pre-nonce QA finalizer.

The worker still performs its available in-session QA for rapid feedback and repair decisions. Those observations and screenshots remain local-only and advisory; they are not uploaded or treated as the authoritative final report. The Action's QA is authoritative because it runs against the exact committed candidate blobs. If Action QA finds a safe, low-risk defect, do not silently edit committed candidates in the Action. Return the finding to the worker; any candidate repair requires a new candidate checkpoint commit and a fresh finalizer run against the new exact digests.

Do not infer capabilities from a prior invocation. Before source research, create a fresh writable output directory and perform one marker write/read/delete. Check Python, Playwright, and worker-installed native Chromium once using the explicit executable-path procedure in the runtime matrix; never launch Playwright's managed browser for worker-local QA. In queue mode, follow [the single-lock workflow](references/worker-lock-protocol.md). For candidate publication, retries, and response handling, follow [the evidence contract](references/evidence-contracts.md); for runtime recovery, follow [the runtime matrix](references/chatgpt-runtime-capability-matrix.md). Perform only in-session advisory QA in [QA requirements](references/qa-requirements.md), using short, phase-specific Python cells. Validate QA code; distinguish harness errors from candidate failures; checkpoint results per candidate and viewport; and rerun affected checks against exact saved bytes after corrections. Screenshots are local QA artifacts only; never upload them or treat them as worker publication deliverables.

### Access failures: recover and continue

Do not treat a blocked website, unavailable Web Search tool, or failed remote-image load as an automatic stop for the run. Follow the bounded fallback in [source research and contact rules](references/source-research.md), record which routes were actually tried, and use only facts supported by the assignment or captured sources. Omit unknown services, locations, contact details, claims, and form fields; never fill gaps with guesses. A source URL or category fallback already allowed by the image policy remains usable when this runtime cannot fetch it; do not require `naturalWidth > 0`, pixel inspection, or a license check before generating. Image bytes, pixels, relevance, and resolution are informational and may remain UNVERIFIED; they do not block candidate generation or native QA. If no suitable source or approved fallback image exists, use full-bleed CSS/color treatments for the hero and visual panels; do not stretch a small image or substitute an unrelated photo. This image-free visual fallback is a complete candidate design, not a partial result or permission request. If an image is unavailable, classify screenshots as layout-only and continue all required checks, using section geometry and computed contrast for the CSS treatment.

Distinguish **continue-work limitations** from **hard stops**. An optional source or image route failing means record the limitation and continue. A transient Python/tool-service error uses the bounded recovery in the runtime matrix; do not abandon completed work or rerun the same failed request unchanged. A changed assignment, competing unexpired lock, or unavailable output storage blocks production writes. If verified inputs are too limited to write truthful business content, do not upload candidates. The candidate checkpoint is the primary worker delivery milestone. Once all three files pass the delivery-safety gate and are committed with verified bytes, the GitHub Actions QA finalizer owns the final PASS/PARTIAL report. Visual, experience, browser, and non-safety static QA findings must remain visible but must not block a safe PARTIAL delivery. Never send the nonce unless the finalizer has committed and independently verified the report beside the candidates, the assignment/lock is current, all candidates are present and safe, source-grounded content and core contact actions are safe, and exact bytes/digests are verified.

### Mandatory end-to-end completion and recovery

Candidate HTML publication is an intermediate checkpoint, not job completion.
The QA-finalizer GitHub Action—not the worker—creates, commits, and verifies
`native-qa.json` beside the three candidates. The required sequence is:
candidate files committed and verified; finalizer run succeeds; final
`native-qa.json` committed and read-back verified; worker confirms the
finalizer result; nonce sent; verifier completion confirmed by the
authoritative job record.

**Do not attempt worker-side QA-report publication.** Never prepare a Python
string for a GitHub report upload, manually copy report text, reconstruct JSON,
or use a second connector/API route. If the finalizer is missing or fails,
preserve the candidate checkpoint and report the exact workflow/run failure.
Do not send a nonce, claim QA publication, or write into a stale lock-scoped
directory. Resume only after revalidating the live assignment and lock.

The Action must independently compute byte counts and SHA-256 from raw
candidate bytes retrieved from GitHub, compute Git blob identities, generate
the report from those exact inputs, and verify the committed report by
read-back. The worker must verify the Action's successful run and the
resulting report commit/read-back before nonce authorization. A successful
workflow dispatch or an upload attempt alone is not verification.

Preserve verified candidate blob SHAs and commits. Do not regenerate or
re-upload candidates because the finalizer failed. If a candidate is repaired,
the repair creates a new candidate checkpoint and invalidates prior QA for
that candidate; the finalizer must rerun against the new checkpoint.

While ownership is valid, keep working through safe, required phases. If the
invocation is interrupted, preserve the checkpoint and let the next authorized
invocation resume the same job after revalidating assignment and lock. Stop
production writes immediately if ownership changes or expires.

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

Record `publication_capability`, `qa_finalizer_capability`, `recovery_mode`,
`candidate_generation_status`, `first_candidate_saved`, and `stop_code` in the
run checkpoint. If preflight passed, the lock is still current, a supported
publication route is available, and `candidate_generation_status` is
`NOT_RUN`, the finalization gate fails: continue the fresh run instead of
returning a terminal status. Once the minimum candidate gate passes, publish
the candidate checkpoint before full browser QA, using the exact ordering,
capability gate, per-file transfer procedure, retry rules, and failure
classification in [the evidence contract](references/evidence-contracts.md).
Do not attempt worker-side QA-report payload preparation or upload. The
GitHub Actions QA finalizer owns report generation and publication.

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

Record the four per-candidate delivery attestations for the finalizer:
truthful source-grounded content, safe core contact actions, no unsafe
forms/file uploads, and standalone HTML document integrity. Each must be
supported by the worker's captured evidence. Publish all three candidates
immediately after this gate; do not wait for full browser QA.

For queue publication, follow the candidate-only ordering and transfer
procedure in [the evidence contract](references/evidence-contracts.md).
The worker commits exactly the three candidate HTML files. The GitHub Actions
QA finalizer creates the report later.

### 4. Full native QA, review, and repair

Apply [QA requirements](references/qa-requirements.md) to each candidate and
exact final bytes for in-session feedback and safe repair decisions. Run
checks in bounded units and save concise local results. A failure or timeout
must not erase completed results. Record whether it was a candidate finding,
harness error, or interrupted tool call, with candidate digest and viewport.
Repair delivery-safety defects and obvious, low-risk defects; do not require
repairing every visual, experience, or cosmetic finding. Avoid repeated or
expensive repair loops. Record any repair and before/after digest, update the
candidate checkpoint under the current lock, and rerun checks affected by
changed bytes.

Worker-local QA is advisory and remains local-only. Screenshots and local
checkpoints are never uploaded. Do not construct a final `native-qa.json`
or attempt to transfer QA results from Python to a GitHub connector. The
authoritative final report is generated by the GitHub Actions QA finalizer
from the exact candidate blobs and the checks it executes in its own runner.

Run only the native static and Chromium checks in
[QA requirements](references/qa-requirements.md), against the exact final
candidate bytes. Do not retrieve or execute the official workflow runner or
produce a separate image-review request. Use canonical Wix original URLs in
production HTML and retain discovered renditions as provenance. Do not
replace unavailable remote images with unrelated or guessed assets. If they
do not load, mark remote images as unavailable under the known runtime
limitation and classify screenshots as layout-only; continue geometry,
contrast, navigation, interaction, and static checks. If the harness throws,
capture its exception type, concise message, candidate digest, viewport,
check group, and last successful checkpoint. A harness failure is an
incomplete check, not a candidate failure or PASS. Make at most one bounded
corrected rerun when practical; otherwise preserve the finding locally and
continue delivery.

### 5. Wait for Action-owned QA publication and signal the verifier

Use [the evidence contract](references/evidence-contracts.md) as the sole
authority for candidate publication, QA-finalizer requirements, report
integrity, and nonce authorization.

The worker publishes only the three candidate HTML files. The dedicated
GitHub Actions QA finalizer independently retrieves those exact committed
blobs, verifies their byte counts and digests, runs authoritative parser and
browser QA, generates `native-qa.json`, and commits it beside the candidates.
The worker must not create, upload, serialize, reconstruct, or commit the
report. The separate post-nonce validator creates the manifest and publishes
the seven-day evidence package. The worker must not upload screenshots,
create sidecar evidence files, assemble an archive, or publish anything to
the evidence-package/`temp` path.

Wait for the finalizer run associated with the candidate checkpoint commit.
Confirm the exact run, report path, report commit/blob IDs, and successful
read-back verification through supported read-only GitHub interfaces. A
workflow run marked successful without those checks is insufficient. Send
the nonce only after the finalizer has committed and independently verified
the report alongside all three candidates.

The Action reports PASS only when every required check passes. Use PARTIAL
when delivery safety passes but one or more quality checks fail, are blocked,
or remain unverified. The Action must preserve actual findings in
`improvement_log`; do not turn failed or unrun checks into PASS. Use FAIL
for an executed delivery-safety failure and BLOCKED for invalid ownership or
unverifiable exact bytes. A PARTIAL report is publishable and proceeds to
the nonce only after its publication and integrity checks pass.

### 6. Save and report

Save the three standalone HTML candidates and local run checkpoint in the run
output directory. Preserve the live assignment's job ID and current lock ID.
Never select or claim another job. For queue work, verify the QA finalizer's
report publication before sending the nonce. After nonce publication, do not
inspect or manipulate downstream Actions; the public verifier owns job
completion and lock/inbox cleanup. Report the actual Action QA result,
published paths, local-only deliverables, and exact blockers. Do not update
queue completion state, promote, deploy, or perform the `content-post` handoff.

## Completion gate

The queue delivery task reaches the nonce stage only when all three named candidate files pass the delivery-safety gate and are committed with exact verified bytes, and the GitHub Actions QA finalizer has committed and independently verified a PASS or PARTIAL `native-qa.json` beside them. The existing verifier must still confirm final job completion. Any post-publication candidate edit invalidates affected digests and requires a new candidate checkpoint and finalizer run. Quality findings remain recorded for follow-up; they do not prevent PARTIAL delivery. Missing image pixels do not block delivery; record `image_content_status: UNVERIFIED` and do not claim image approval.

## Safe output rule

Standalone runs create local POC files only unless the user separately requests a repository write. A queue-worker invocation is authorized to publish only the three candidate HTML files to the private results path assigned to its current job and live `lock_id`, using the scheduled worker's GitHub integration. The dedicated GitHub Actions QA finalizer owns creation and publication of `native-qa.json` in that same directory. It must not publish screenshots or evidence-package files. The validator Action owns the evidence path/package. This publication does not deploy or overwrite a business website.
## Queue ownership

Use the single global lock procedure in
[`worker-lock-protocol.md`](references/worker-lock-protocol.md). Store its
`lock_id` in the local run checkpoint and preserve it through retries and
continuations. Workers may replace an expired lock for the same current
assignment with a fresh UUID through the atomic lock update; the verifier
removes the current lock after verified completion. Workers never clear or
extend a lock.


Candidate exact-byte upload, retry, and response handling are defined in [the evidence contract](references/evidence-contracts.md); Action-owned QA finalization and runtime recovery are defined in the evidence contract and [runtime matrix](references/chatgpt-runtime-capability-matrix.md). Worker runs must not pause, disable, or reschedule the recurring automation.
