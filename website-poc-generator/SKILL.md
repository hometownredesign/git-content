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
- `skills/website-poc-generator/references/evidence-contracts.md`
- `skills/website-poc-generator/references/chatgpt-runtime-capability-matrix.md`
- `skills/website-poc-generator/references/worker-lock-protocol.md`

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

Private queue documentation retrieval is governed by the scheduled
worker entrypoint's **resilient private documentation retrieval** procedure.
Before reading an assignment or live lock, retrieve the canonical queue README
and all three schemas from the live private `chatgpt-worker` branch. A failed
`fetch_file` call for a file listed in the verified tree is not proof that
the file is missing: use the documented Contents API and raw-content
fallbacks, pinned to the same resolved branch head, and verify the exact
content against the tree's blob SHA. Do not guess paths, change branches, or
use cached documentation.

Do not confuse the required `schemas/in-progress.schema.json` documentation
with the live `current-todo/in-progress.json` lock. The schema is required;
the live lock file is legitimately absent when no worker owns the assignment.
After the documentation gate, inspect a complete branch-pinned tree or exact
`current-todo/` listing. If the live lock path is absent from that verified
listing, treat the state as **no lock exists** and follow the single-lock
protocol to create a fresh lock through its non-forced atomic branch update.
Do not attempt to fetch a path the tree proves absent, and do not report that
404 as a private-repository access failure. If the path is present, retrieve
and verify it; a failed route must fall through to the other documented
routes. If the tree cannot establish presence or absence, or a present file
cannot be retrieved and verified, stop before production writes and report
the exact path, branch head, attempts, and errors. Never infer absence from a
failed fetch or infer absence from an incomplete/truncated tree.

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

For queue work, follow the ordered worker lifecycle in [the generation worker contract](../../chatgpt_worker/GENERATION_WORKER_CONTRACT.md). The [single-lock protocol](references/worker-lock-protocol.md) is authoritative for assignment ownership, lock identity, lease, resume, reclaim, and fencing. The [evidence contract](references/evidence-contracts.md) is authoritative for candidate/QA-report publication, local QA artifacts, digests, retries, and nonce. The worker cannot create GitHub Actions artifacts and must not call the Actions artifact API. The worker publishes only the three candidate HTML files and worker-authored `native-qa.json` to the private `chatgpt-worker` results path. After the nonce, GitHub Actions independently validates the four files, creates and uploads the evidence package as a seven-day Actions artifact, and passes it to a separate finalizer Actions job. The finalizer downloads the artifact and revalidates the live assignment and lock before completion. The private `temp` branch is not used by this protocol. A standalone skill run without queue context may omit queue identifiers.

## Workflow

Use the following compact sequence. Open linked references at the phase where they apply; do not load every detailed reference before preflight.

### 0. Preflight, generation, QA, and publication

The queue lifecycle is: **refresh instructions → confirm assignment → inspect the actual GitHub publication capability → acquire/resume lock → generate and safety-check three candidates → complete available native QA → generate and validate native-qa.json locally → publish all four files together in one candidate checkpoint commit to private `git-content-private:chatgpt-worker` → verify candidate bytes and QA-report semantics → send nonce → existing GitHub validator and verifier**.

The worker creates exactly four publication files in the same lock-scoped results directory:
- candidate-forty.html
- candidate-landed.html
- candidate-story.html
- native-qa.json

The worker generates native-qa.json from the exact final saved candidate bytes and QA actually performed. It includes the three candidate byte counts and SHA-256 values, the job and current lock identity, QA status, actual check outcomes, and an actionable improvement_log for every failed, blocked, unverified, or unmet quality finding. A PARTIAL report must not have an empty improvement_log when shortcomings exist. Do not claim PASS for checks that did not run and pass. The report is a worker deliverable; no separate GitHub Action is needed to create it.

**No local verifier staging or execution gate:** Do not fetch, stage, import, or execute
`qa_compat.py`, `build_evidence_artifact.py`, `run_paths.py`, or the
Actions regression suite as a prerequisite for report creation, publication,
or nonce delivery. Do not attempt to relay verifier source code from the
authenticated connector into a separate Python/container runtime. Connector
response-to-runtime transport is not a production capability requirement.
The worker does not need to reproduce or import the production validator.

**Actions is the executable authority.** GitHub Actions validates the exact
committed four-file checkpoint in its authorized environment. The worker
performs the stable report-contract, ownership, candidate digest, strict JSON,
delivery-safety, attribution, improvement-log, and committed read-back checks
defined in this skill and the evidence contract. It must not locally
reimplement the Actions validator or require parity with its private helper
functions. If a report-contract rule is unclear, use the canonical report
requirements in the evidence contract and the explicit requirements below;
do not make local source-code staging a gate. A missing connector-to-runtime
transport route, local Python import, or verifier module is never by itself a
publication blocker.

**Exact serialized delivery-safety input contract (mandatory):** The
worker-side audit must validate these exact JSON locations and types before
publication; equivalent information elsewhere in the report is not a
substitute.

- Top-level `delivery_safety` is an object with `status: "PASS"` and
  `checks` as an **array**, not an object/map. It contains exactly one
  record for each required ID. Each record is an object with `id` equal to
  the required check ID, `status: "PASS"`, and a non-empty `evidence`
  string. Required IDs are `truthful_source_grounded_content`,
  `safe_core_contact_actions`, `no_unsafe_forms_or_file_uploads`, and
  `standalone_html_document_integrity`.
- In each candidate's `checks` array, include a record with
  `name: "delivery_safety"`, `status: "PASS"`, and a non-empty
  `summary`. **Because the production normalizer currently uses literal
  substring checks, the summary must contain all three exact lowercase
  tokens/phrases (case-insensitive matching): `truthful`, `safe contact`,
  and `no upload` (or `no file upload`).** Use explicit, truthful wording
  such as: "Truthful source-grounded content is supported by the assigned
  business sources. Safe contact actions are limited to the verified
  telephone link. No upload controls, file inputs, or attachment flows are
  present." Adapt the facts to the actual candidate; do not copy claims that
  are not true. This candidate-local summary is required for every
  candidate; top-level attestations alone are insufficient.
- In each candidate's `checks` array, the
  `standalone_dependency_free_html` record must have `status: "PASS"`
  and either a `summary` that explicitly states there is one embedded
  stylesheet, no external stylesheet, and no external script, or an
  `evidence` object with boolean fields
  `embedded_stylesheet: true`, `external_stylesheet: false`, and
  `external_script: false`. A generic evidence string is not a substitute
  for the required summary or structured object.
- These attestations must be derived from the actual saved HTML and verified
  source material. Never mark them PASS merely to satisfy the schema.
  Remote-image rendering limitations and unverified source contact-form
  details remain separately and honestly represented in native QA; they do
  not change these delivery-safety fields unless the actual candidate
  content fails the stated safety requirements.

The worker-side audit must reject an object-map at top-level
`delivery_safety.checks`, a missing candidate-local `delivery_safety`
summary, or an unsupported standalone check shape. Do not locally stage,
import, execute, or reproduce the Actions validator. GitHub Actions remains
the sole executable authority and independently validates the committed
four-file checkpoint.

At minimum, the worker's local duplicate-key-safe audit must explicitly
verify all of the following against the exact report object that will be
published:

- Top-level `schema_version` is integer `1`; `run_id` is a non-empty
  string; at least one of `created_at` or `created_at_utc` is a valid
  timezone-aware ISO-8601 timestamp (if both are present, they identify the
  same instant); `runtime_profile` is exactly
  `chatgpt_native` or `browser_github_limited`; and
  `finished_checks` is boolean `true`.
- Top-level `job_id` and `lock_id` exactly match the live assigned job and
  current owned lock. Top-level `native_qa_status` is exactly `PASS` or
  `PARTIAL`. **Top-level `delivery_status` must be the string
  `VERIFIED` exactly.** This is a separate report-level field; a nested
  candidate delivery status, a prose statement, or a local checkpoint value
  does not satisfy it. Do not lowercase, infer, or silently substitute this
  value. The source URL's hostname must match the queued website hostname.
- Top-level `improvement_log` is an array. Every entry is an object with a
  valid `candidate_slot`, a non-passing `status`, and non-empty string
  fields `category`, `severity`, `check`, `finding`, and
  `recommended_adjustment`. A PARTIAL report must have a non-empty log.
  Every non-passing named candidate check must have its own matching entry
  for the same slot and exact case-sensitive check name; every candidate
  shortcoming must be represented; and every failed viewport must have the
  required `browser_viewport_and_interaction_matrix` entry.
- `candidate_results` is an array of exactly three objects, with Forty,
  Landed, and Story represented exactly once, each using its assigned
  template and exact filename. Each candidate's `delivery_status` is
  exactly `VERIFIED`. Its `delivery_checks` array contains each required
  check exactly once, each with status `PASS` and a non-empty finding:
  `truthful_source_grounded_content`,
  `safe_core_contact_actions`,
  `no_unsafe_forms_or_file_uploads`, and
  `standalone_html_document_integrity`.
- Each candidate has array-valued `failures` and `static_errors`, an
  allowed `status` (`PASS` or `PARTIAL`), an allowed
  `static_check_status`, valid named QA checks and viewport records, and
  `quality_dimensions` as an object containing `functional`, `visual`,
  and `experience`. Each dimension must itself be an object with an
  allowed status and non-empty evidence. Candidate byte counts, SHA-256 values, UTF-8/HTML5 structure, template attribution, standalone dependency rules, file-upload prohibition, and overall PASS/PARTIAL consistency must satisfy the stable requirements in this skill and the evidence contract. Each candidate's HTML source comment must name its assigned template (Forty, Landed, or Story) and include the exact wording `Creative Commons Attribution 3.0 Unported` and `No endorsement implied.`. Verify the actual saved HTML comments directly; do not infer attribution from QA prose.

Do not publish based on a partial checklist. Audit the report fields and committed bytes required by this skill and the evidence contract. GitHub Actions performs authoritative executable validation.
If a report field, ownership value, candidate digest, or committed read-back
cannot be verified, preserve the candidates and queue state and report the
exact unresolved item; do not send a nonce.

**Committed-report identity check is mandatory before nonce:** After the
four-file commit, resolve the exact lock-scoped run directory from the
complete private branch tree and fetch `native-qa.json` from that exact
directory and commit. Do not use a root-level file, a different run, a
local copy, or a worker summary as a substitute. Parse the fetched bytes
with duplicate-key rejection; verify Git blob identity, byte count, SHA-256,
and semantic equality with the locally audited report. Then independently
assert from the fetched top-level JSON object that
`delivery_status == "VERIFIED"`, `job_id` and `lock_id` match, and all
candidate references/digests still match the three committed HTML files.
Record the exact run path, commit, QA blob SHA, report SHA-256, and the
observed top-level `delivery_status` value in the local checkpoint. If any
comparison or assertion fails, do not send the nonce. Correct only the report
when candidate bytes remain valid, republish all four files together in one
new checkpoint commit, and repeat the complete read-back audit. Never
silently trust a worker-reported value that differs from the committed JSON.

**Before publishing, enforce exact validator parity for improvement_log:**
for every candidate checks[] item with status other than PASS or
NOT_REQUIRED, add a separate log entry using that candidate's exact slot_id
as candidate_slot and the exact case-sensitive check name as check. A Landed
failure named exact_saved_bytes_and_static_requirements therefore requires
that exact check string in a Landed improvement-log entry; another Landed
issue does not cover it. Add the required browser-matrix entry for any failed
viewport, and cover every candidate-level shortcoming. Run the deterministic worker-side report consistency audit defined in references/evidence-contracts.md against the final report before publication. It checks the documented report contract and exact improvement-log matching; it must not import, stage, or imitate private Actions validator code. If it fails, correct the QA report rather than changing sound HTML, rerun the audit, and only then publish the four-file checkpoint.

Before acquiring or replacing the global lock, inspect the actual GitHub publication tool inventory and complete schemas, then prove an isolated Python-to-GitHub Base64 handoff using four unreferenced Git blobs. **The primary bridge is direct tool-argument transport; Files Library uploads are optional fallback only, never a mandatory preflight dependency.** Python reads representative HTML and JSON fixtures as raw bytes, records byte counts and SHA-256 values, and creates unwrapped Base64 ASCII strings with no terminal newline. Transfer each exact string from the Python result into `mcp__GitHub__create_blob` with `encoding: "base64"`; do not route through Files merely out of habit. Fetch each blob with `mcp__GitHub__fetch_blob`. For the currently verified connector, `fetch_blob` returns decoded UTF-8 text in its `content` field and has no separate encoding field; re-encode that string as UTF-8 bytes and compare byte-for-byte with the original raw bytes, including count and SHA-256. If the live schema or behavior differs, inspect the actual response and establish a provable byte-preserving decode path; never infer Base64 from a missing encoding field. Test HTML and JSON both with and without terminal newlines, include non-ASCII UTF-8, and parse JSON with duplicate-key rejection and semantic equality. These tests create unreferenced blobs only: no tree, commit, branch update, or production result path. The direct route passes only when the Base64 strings are transferred without truncation or alteration and every blob read-back passes exact byte/count/hash and JSON checks. If direct tool-argument transport is genuinely unavailable or rejects a payload-size limit, use the Files Base64 bridge as a fallback and verify exact retrieved Base64 text before blob creation. A Files rate-limit or upload-limit response is specific to that optional route: do not classify it as GitHub publication failure or stop if direct transport is available. If Files fallback is temporarily rate-limited, honor its stated retry interval with at most two fresh attempts after the initial attempt while doing only independent read-only preparation; then use the direct route if its end-to-end test passed. Do not create repeated staging folders or loop retries. Temporary Library cleanup is best-effort housekeeping and never gates production. The capability gate fails only when neither a supported transport route nor required GitHub blob creation/read-back can be proven, or when byte/JSON integrity fails. Follow [the evidence contract](references/evidence-contracts.md). Never append newlines, normalize, repair, truncate, or reconstruct payloads. Record tool names/schemas, transport route used, encoding behavior, fixture hashes/results, blob SHAs, read-back results, and any Files throttle/cleanup errors in the local checkpoint. Complete the isolated test before production lock acquisition; otherwise leave production queue state untouched.

**Hard ordering invariant — no lock before preflight PASS:** The isolated four-fixture Base64/GitHub round-trip is a mandatory pre-lock gate for every fresh production invocation and every invocation that would replace an expired lock. Do not create, replace, or otherwise write the production lock until all four fixtures have individually passed exact Base64 argument transport, decoded byte equality/count/SHA-256, Git blob identity, and duplicate-key-safe JSON semantic equality for both JSON fixtures. Tool discovery, a prior worker's successful test, a partial fixture set, or a later successful test does not satisfy this gate. Record a machine-readable checkpoint before any lock write: `publication_preflight.status = "PASS"`, all four fixture results, the transport route used, and observed tool/schema/encoding details. If direct transport is genuinely unavailable or size-limited, Files fallback may satisfy the gate only after its own exact Base64 transfer and blob read-back checks pass. A Files rate-limit does not fail the gate when direct transport has passed. If neither supported route completes all checks, set status to FAILED/BLOCKED and leave production queue state untouched. If a lock already exists and is unexpired, do not modify it; resume only under the lock protocol after this invocation's required preflight passes. A lock write attempted before this checkpoint is a process violation: stop further production writes, preserve the exact branch state, and report it; do not disguise a post-lock test as a pre-lock pass.

Generate and validate all four files locally before publication. For each file, calculate raw byte count and SHA-256 from final saved bytes, Base64-encode the exact bytes without line wrapping or a terminal newline, and pass that exact string directly to `mcp__GitHub__create_blob` with `encoding: "base64"`. Fetch each blob, honor the actual returned encoding contract, decode to bytes, and require exact byte equality, byte count, SHA-256, and Git blob identity against the original saved file. Use Files Base64 upload/read only if direct tool-argument transport is demonstrably unavailable or a payload-size limit is observed; a temporary Files throttle must not block an available direct route. Follow the bounded fallback retry policy in the evidence contract and runtime matrix. For `native-qa.json`, also parse both original and decoded read-back bytes with duplicate-key rejection and compare the parsed values semantically: all keys and scalar values must match, object-key order and insignificant whitespace may differ, and array order must remain unchanged. Recheck schema, job/lock identity, source host, candidate filenames/counts/SHA-256 values, delivery-safety attestations, and improvement-log completeness. Do not normalize, append a newline, repair, or reconstruct any payload. The report's committed byte count and SHA-256 must describe the decoded bytes actually read back. Once each file passes its applicable verification, place all four blobs in one tree and one commit in the current lock-scoped directory in `hometownredesignsites/git-content-private`, branch `chatgpt-worker`. Update that exact private `chatgpt-worker` branch using the existing non-forced, concurrency-safe ref-update procedure. The verifier creates its evidence package in the workflow workspace and uploads it as a seven-day GitHub Actions artifact; it does not publish evidence to a private Git branch. Never publish candidate HTML, worker-generated `native-qa.json`, or worker-created manifests/evidence packages to a separate evidence branch. Do not split the QA report into a later commit or trigger a second workflow to create it.

After the four-file commit, read back all four committed files. Require exact byte equality, byte counts, SHA-256 values, and Git blob identity for each HTML candidate. For `native-qa.json`, require successful duplicate-key-safe parsing and semantic equality with the locally validated report; verify schema, job/lock identity, candidate references/digests, delivery-safety attestations, and improvement-log completeness. Record the committed report's actual byte count, SHA-256, blob SHA, and semantic read-back result. Preserve the commit SHA, blob SHAs, and verification results in the local checkpoint. If any file fails its applicable verification, do not send the nonce. Resume from the last verified Git object using the evidence contract; do not regenerate already verified candidates or create a competing partial publication.

After the four-file commit and read-back verification, attempt to delete temporary Files Library staging files/folders created for the production transfer. Cleanup is best-effort and MUST NOT gate the final live assignment/lock check or nonce. If deletion returns 401/403, times out, fails, or cannot be confirmed, record the exact error and temporary item references in the local checkpoint as cleanup_status PENDING or FAILED, then continue the authorized delivery lifecycle. Do not loop retries, create replacement staging folders, or claim cleanup succeeded. Never delete source deliverables or unrelated Library content.

Only after all four files are committed and independently read-back verified under their applicable rules (exact bytes for HTML; semantic JSON equality for the report), and the live assignment/lock remains current, send the nonce once through the existing opaque `signal.json` update on the public `worker-evidence-ready` branch. That push triggers the post-nonce GitHub Actions workflow. Its validation/upload job retrieves the worker QA report and candidate files from the private results commit, verifies report and candidate byte counts/SHA-256 values, validates native-qa.json, confirms the report's candidate digests match the committed HTML, checks delivery-safety attestations and improvement_log, then generates the manifest and uploads the evidence package as a seven-day Actions artifact. A separate finalizer job downloads that artifact, rechecks the private commit and live assignment/lock, and completes the verifier handoff. The worker verifies returned Git blob IDs, exact HTML read-back, and semantic JSON read-back before nonce delivery. The validator must not generate or repair the worker's QA report. The worker must not claim completion until the finalizer/verifier confirms the authoritative job record.

The worker's local screenshots and other diagnostic artifacts remain local-only. They are not part of the four-file publication set. The worker's QA report records what was actually checked; the GitHub validator independently certifies the committed bytes and report consistency. Visual, experience, browser, and other non-safety quality findings may produce PARTIAL, but they do not block delivery when all three candidates pass delivery-safety checks and the three HTML files pass exact-byte verification and the QA report passes semantic read-back verification. Delivery-safety failure, invalid ownership, missing files, report inconsistency, or unverifiable bytes blocks nonce delivery.

Do not infer capabilities from a prior invocation. Before source research, create a fresh writable output directory and perform one marker write/read/delete. Check Python, Playwright, and worker-installed native Chromium once using the explicit executable-path procedure in the runtime matrix; never launch Playwright's managed browser for worker-local QA. In queue mode, follow the single-lock workflow in references/worker-lock-protocol.md. For publication, retries, and response handling, follow references/evidence-contracts.md; for runtime recovery, follow references/chatgpt-runtime-capability-matrix.md. Perform in-session QA using references/qa-requirements.md, with short phase-specific Python cells. Validate QA code; distinguish harness errors from candidate failures; checkpoint results per candidate and viewport; and rerun affected checks against exact saved bytes after corrections. Screenshots are local QA artifacts only; never upload them or treat them as publication deliverables.

### Access failures: recover and continue

Do not treat a blocked website, unavailable Web Search tool, or failed remote-image load as an automatic stop for the run. Follow the bounded fallback in [source research and contact rules](references/source-research.md), record which routes were actually tried, and use only facts supported by the assignment or captured sources. Omit unknown services, locations, contact details, claims, and form fields; never fill gaps with guesses. A source URL or category fallback already allowed by the image policy remains usable when this runtime cannot fetch it; do not require `naturalWidth > 0`, pixel inspection, or a license check before generating. Image bytes, pixels, relevance, and resolution are informational and may remain UNVERIFIED; they do not block candidate generation or native QA. If no suitable source or approved fallback image exists, use full-bleed CSS/color treatments for the hero and visual panels; do not stretch a small image or substitute an unrelated photo. This image-free visual fallback is a complete candidate design, not a partial result or permission request. If an image is unavailable, classify screenshots as layout-only and continue all required checks, using section geometry and computed contrast for the CSS treatment.

Distinguish **continue-work limitations** from **hard stops**. An optional source or image route failing means record the limitation and continue. A transient Python/tool-service error uses the bounded recovery in the runtime matrix; do not abandon completed work or rerun the same failed request unchanged. A changed assignment, competing unexpired lock, or unavailable output storage blocks production writes. If verified inputs are too limited to write truthful business content, do not upload candidates. All three candidates and the worker-generated native-qa.json are one four-file delivery set. Visual, experience, browser, and non-safety static QA findings must remain visible but must not block a safe PARTIAL delivery. Never send the nonce unless all four files are committed together and independently read-back verified under their applicable rules, the assignment/lock is current, all candidates pass delivery safety, and the report metadata and candidate digests match the committed HTML bytes.

### Mandatory end-to-end completion and recovery

Candidate HTML and QA report publication form one checkpoint, not separate
stages. The worker generates native-qa.json from the final candidate bytes
and QA actually performed, then commits it in the same tree/commit as the
three candidate HTML files.

The required sequence is: generate and safety-check candidates; complete
available QA; generate and validate native-qa.json; publish all four files
together; read back and verify all four exact files; delete and confirm deletion
of all production-transfer staging files/folders in Files Library; revalidate
live assignment/lock; send nonce once; confirm verifier completion from the
authoritative job record.

Do not create a separate QA-finalizer workflow or poller/continuation worker:
the existing post-nonce workflow has a distinct finalizer job. Do not omit
native-qa.json from the candidate commit or publish it in a later commit. Do
not send the nonce after only the HTML files are committed.

Preserve verified blob SHAs and commits. If a candidate is repaired, update
its report digest and republish the complete four-file set in one new
checkpoint commit under the current lock. If publication fails, preserve
successful Git objects and resume from the last verified object; do not
regenerate already verified candidates. Never write into a stale
lock-scoped directory.

The post-nonce GitHub Actions validation job independently retrieves and
certifies the four committed files. It verifies byte counts, SHA-256 values,
Git blob identities, report schema, job/lock identity, candidate digest
references, delivery-safety attestations, and improvement-log completeness.
It then generates the manifest and uploads the evidence package as a seven-day
GitHub Actions artifact. A distinct finalizer job downloads the artifact,
rechecks the private commit and live assignment/lock, and completes the fenced
job. The validator does not generate or repair native-qa.json.

### Post-nonce validator feedback and bounded self-repair loop

The nonce is a trigger, not the end of the worker's responsibility. After
sending it, observe the exact matching Actions run read-only and wait for the
validator/upload job to reach a terminal state. Use the run's job list,
annotations, and failed-job logs as the authoritative diagnostic input. Do
not rely on notification email text, stale runs, or a worker's guess about
the failure.

Classify the result before acting:

- **Queued/in progress:** wait using bounded checks; do not republish or send
  another nonce while the matching run is still active.
- **Validator passed / finalizer running:** wait for finalizer completion and
  then confirm the authoritative job record.
- **Validator failed:** retrieve all relevant annotations and failed-job logs.
  Extract every actionable failure, map it to the exact report field,
  candidate slot/check, committed file, or workflow contract, and build one
  consolidated repair plan. Correct all understood findings in the same
  recovery cycle rather than fixing only the first error.
- **Discovery/startup/infrastructure failure:** distinguish it from a
  validator rejection. Use bounded retry only when the run diagnostics show
  a transient or recoverable infrastructure condition. Do not alter
  candidate content to address a workflow startup problem.
- **Finalizer failed after validation passed:** do not change candidate HTML
  or QA merely to retry finalization. Preserve the validated checkpoint and
  report the exact finalizer/ownership failure; only use the documented
  finalizer recovery path if one exists.

For a validator rejection, repair only what the diagnostics require. Prefer
report-only corrections when candidate bytes are sound. If HTML changes are
necessary, rerun affected static/browser checks and recompute byte counts,
SHA-256 values, and every dependent QA field. Preserve unaffected candidates
and all successful prior evidence. Never weaken safety requirements,
fabricate evidence, suppress a finding, or edit the validator to force a pass.

Before retry publication, revalidate the live assignment and lock identity
and lease. Publish the complete four-file set together in a new checkpoint
commit using the existing non-forced concurrency-safe protocol; verify all
four committed files and report semantics by read-back. Then send a fresh
nonce using the established signal protocol. Observe the new matching run
and repeat the same diagnostic loop.

Bound the recovery loop to at most **two validator-driven repair
republishings after the initial nonce** in one worker invocation. Each retry
must make a substantive, diagnostics-linked correction; never replay an
unchanged checkpoint or resend a nonce without a new verified commit. If
the validator still fails after the bound, or the diagnostics are ambiguous,
contradictory, unavailable, or indicate a code/workflow defect outside the
worker's authority, preserve all checkpoints and stop with exact run/job IDs,
annotations, log excerpts, attempted repairs, and the next safe action.
A later authorized invocation may resume from the latest verified checkpoint.

The worker must not mutate queue state to declare completion. Only the
separate Actions finalizer may complete the job, clear the matching assignment
and lock, and advance the inbox. Report the exact furthest confirmed phase:
AWAITING_VERIFIER, VALIDATOR_FAILED, VALIDATOR_PASSED, FINALIZER_FAILED,
or VERIFIER_COMPLETED.

While ownership is valid, keep working through safe, required phases. If the
invocation is interrupted, preserve the checkpoint and let the next authorized
invocation resume the same job after revalidating assignment and lock. Stop
production writes immediately if ownership changes or expires.

After nonce publication, the worker MUST perform bounded, read-only
observation of the matching GitHub Actions run. This is not queue mutation or
finalization: the worker may inspect run status, job status, annotations, and
validator logs, but must never dispatch workflows, alter Actions state, create
artifacts, or write completion/assignment/lock state. Match the run to the
exact nonce-triggered signal, job_id, lock_id, and published checkpoint commit;
never react to an unrelated or stale run. Wait for a terminal validator result
within a bounded observation window. If still queued/in progress, preserve the
checkpoint as AWAITING_VERIFIER and resume observation only while the same
authorized invocation/runtime remains active; do not start a duplicate run
merely because the first has not completed.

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

### Post-lock progress gate — mandatory forward execution

**Lock acquisition is not a deliverable, a checkpoint at which to end the run,
or permission to return a status-only response.** In queue mode, the worker
must complete the current-invocation output/runtime/publication preflight
before any fresh lock write or expired-lock replacement. If any mandatory
preflight item fails or remains unverified, do not acquire or replace the lock.
Record the exact failed check and stop before production queue writes.

After the preflight passes and this invocation acquires or validly resumes the
lock for the live assigned job, it must immediately proceed into production
work in the same invocation. Do not end the turn, yield control voluntarily,
ask the user to restart it, or return a checkpoint/report merely because the
lock was acquired, the assignment was identified, or a run-state file was
written. The lock is an ownership guard for doing the work, not the work
itself. The worker is expected to generate the three candidates, complete
available QA, publish the four-file checkpoint, verify read-back, and perform
the authorized nonce handoff, subject only to the explicit safety and
ownership gates below.

If a previous runtime's local directory, candidate files, or checkpoint are
missing, that is a recovery branch, not a stop condition. Set
`recovery_mode` to `RESUME` only when exact prior artifacts are accessible
and rehashed; otherwise set it to `FRESH`, create a new run ID and output
directory, and generate candidates from the current verified business facts
under the same job and lock. Do not reuse old paths, hashes, or QA results.
Do not reacquire the same job merely to get a new run directory while the
current lock remains valid.

**No silent post-lock stop:** If the current assignment and lock remain valid,
the output preflight passed, and no explicit hard blocker has been observed,
the worker must attempt candidate generation. In particular,
`candidate_generation_status: NOT_RUN` is never an acceptable terminal
outcome after successful lock acquisition. A checkpoint that ends at
`LOCK_ACQUIRED` without an observed blocker is a process failure, not a
successful partial run. Do not describe such a run as blocked, completed, or
waiting for a later scheduled cycle.

Before returning a terminal `PARTIAL` or `BLOCKED` report, the worker must
either have attempted candidate generation or record one of these concrete
stop codes with the observed evidence and last successful phase:
`ASSIGNMENT_CHANGED`, `LOCK_LOST_OR_EXPIRED`, `OUTPUT_STORAGE_FAILED`,
`EXPLICIT_SERVICE_QUOTA`, `INSUFFICIENT_VERIFIED_FACTS`,
`PERSISTENT_RUNTIME_FAILURE`, or `PUBLICATION_TOOL_UNAVAILABLE`.
A stop code is valid only when its condition was actually observed in this
invocation. Use the evidence contract for the
`PUBLICATION_TOOL_UNAVAILABLE` capability test and publication-specific
stop evidence. A quota code requires an actual service quota/reset message.
A persistent runtime failure requires the bounded recovery in the runtime
matrix to have been attempted and failed. A missing prior checkpoint or
missing prior local artifacts is not a stop code; use `recovery_mode: FRESH`.

If the host/runtime actually interrupts or terminates execution after lock
acquisition, record `EXECUTION_INTERRUPTED` separately from a technical
blocker, with the exact observed interruption, timestamp, last successful
phase, current lock/assignment revalidation result, and all preserved
artifacts. Do not invent an interruption or use it to explain an ordinary
voluntary stop. The next authorized invocation must revalidate and resume
the same assignment/lock when still valid, or follow the lock protocol's
same-assignment reclaim procedure if expired. Never leave the job at
`LOCK_ACQUIRED` by choice.

Record `publication_capability`, `qa_report_capability`,
`recovery_mode`, `candidate_generation_status`, `first_candidate_saved`,
and `stop_code` in the run checkpoint. If preflight passed, the lock is
still current, a supported publication route is available, and
`candidate_generation_status` is `NOT_RUN`, the execution gate fails:
continue the fresh run instead of returning a terminal status. Once the
three candidates pass delivery safety, complete available QA, generate and
validate native-qa.json, then publish all four files together using the
ordering, capability gate, per-file transfer procedure, retry rules, and
failure classification in [the evidence contract](references/evidence-contracts.md).

Treat the workflow as independently checkpointed phases, not one
all-or-nothing attempt. For each operational failure, follow that step's
authoritative recovery procedure. If a corrected retry also fails, mark only
that step `BLOCKED`, preserve the exact tool response and artifacts already
completed, and continue every remaining safe, independent task. Record the
operation and tool, whether a call was made, the exact response or exception,
attempt count, expected/returned identifiers when applicable, last
successful checkpoint, and next safe action. Do not describe an unissued
call as a GitHub rejection. Do not return a generic blocked report while QA,
evidence preparation, candidate delivery, or other authorized work remains
possible.

If a lock expires, changes, or is replaced, stop production GitHub writes
immediately. Continue only local checks, preservation of already-created
local files, and reporting when the output directory remains available; do
not acquire another customer's job or use an obsolete lock.
A required safety gate is not skippable: before the output canary passes,
on an explicit account-quota/reset message, without the current assigned
job and owned lock, or when source facts cannot support truthful content,
do not generate or write production artifacts. Continue allowed read-only
work and deliver the resulting status/research; do not bypass the gate with
another worker or executor.

The final response must include links to all deliverables actually saved,
a per-phase status (`PASS`, `PARTIAL`, `BLOCKED`, or `NOT RUN`), and
the exact operation/error for any incomplete step. “Partial” is a valid
delivery; silently stopping is not. Never claim a remote upload, evidence
validation, or completion that did not occur. The evidence contract defines
the exact conditions for nonce authorization.

The skill lifecycle is 3 initial slot attempts plus at most 3 targeted retries,
one per failed slot.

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

Record the four per-candidate delivery attestations in native-qa.json:
truthful source-grounded content, safe core contact actions, no unsafe
forms/file uploads, and standalone HTML document integrity. Each must be
supported by the worker's captured evidence. Publish all three candidates
immediately after this gate; do not wait for full browser QA.

For queue publication, follow the four-file ordering and transfer procedure
in [the evidence contract](references/evidence-contracts.md). The worker
commits the three candidate HTML files and native-qa.json together.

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

Worker QA results are recorded in the worker-generated native-qa.json.
Generate the report from the exact final saved candidate bytes and checks
actually performed. Screenshots and local checkpoints remain local-only.
Publish the report with the three candidates in one commit; the existing
post-nonce validator independently certifies the committed report and bytes.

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

### 5. Publish the four-file checkpoint and signal the verifier

Use [the evidence contract](references/evidence-contracts.md) as the sole
authority for four-file publication, report integrity, and nonce authorization.

The worker generates native-qa.json locally after QA and validates its schema,
job/lock identity, candidate references, exact candidate byte counts and
SHA-256 values, delivery-safety checks, and improvement_log. It publishes
candidate-forty.html, candidate-landed.html, candidate-story.html, and
native-qa.json together in one tree/commit in the assigned private results
directory on `hometownredesignsites/git-content-private:chatgpt-worker`.
Never publish worker deliverables or verifier evidence to a private `temp` branch. The verifier keeps its evidence package in the Actions workspace and uploads it as a seven-day GitHub Actions artifact.
Verify all four returned blob IDs; require exact read-back bytes for the three
HTML files and semantic JSON read-back for `native-qa.json` before sending the nonce.

The post-nonce GitHub Actions validation job independently checks the worker QA report and three candidate files from the pinned private results commit. It validates the report, compares each candidate's actual byte count and SHA-256 with the report, certifies delivery safety and improvement-log completeness, records the QA report's own byte count/SHA-256 in the evidence manifest, and uploads the evidence package as a seven-day Actions artifact. A distinct downstream finalizer Actions job downloads that artifact, rechecks its manifest and metadata, confirms the private branch still matches the validated commit, independently revalidates the live assignment and lock, and completes the fenced job. The worker does not create, upload, or manage the artifact, or call an Actions dispatch API. It may inspect the matching post-nonce Actions run and validator diagnostics read-only under the bounded repair loop below. Its only trigger signal is the authorized opaque nonce update to `signal.json` on the existing `worker-evidence-ready` branch; that push triggers the workflow.

The worker report may record PASS only when it records
all required checks passing. PARTIAL is accepted when delivery safety passes
but one or more quality checks fail, are blocked, or remain unverified, and
the improvement_log accurately records the shortcomings. FAIL or BLOCKED,
unsafe delivery, invalid ownership, missing files, malformed report, or
HTML byte mismatch or QA-report semantic mismatch prevents nonce authorization. The worker sends the nonce once after all four files pass their applicable read-back verification and live ownership is current.

### 6. Save and report

Save the three standalone HTML candidates and local run checkpoint in the run
output directory. Preserve the live assignment's job ID and current lock ID.
Never select or claim another job. For queue work, verify exact HTML
read-back and semantic QA-report read-back for the four-file commit before
sending the nonce. After nonce publication, follow the bounded, read-only
Actions observation and validator self-repair loop above. Never manipulate
Actions state or update queue completion/assignment/lock state; the public
finalizer owns completion and lock/inbox cleanup. Report the actual worker QA
result, every validator attempt and repair, published paths, local-only
deliverables, and exact furthest verified phase. Do not promote, deploy, or
perform the `content-post` handoff.

## Completion gate

The queue delivery task reaches the nonce stage only when all three candidate files and the worker-generated native-qa.json are committed together, the HTML candidates pass exact byte/read-back verification, and the report passes semantic JSON read-back verification. The post-nonce validator Actions job independently certifies the four-file publication and uploads the evidence artifact; a separate finalizer Actions job downloads it and revalidates the live lock before completion. The existing verifier must still confirm final job completion. Any post-publication candidate edit invalidates affected digests and requires a new four-file checkpoint commit. Quality findings remain recorded for follow-up; they do not prevent PARTIAL delivery. Missing image pixels do not block delivery; record image_content_status as UNVERIFIED and do not claim image approval.

## Safe output rule

Standalone runs create local POC files only unless the user separately requests a repository write. A queue-worker invocation is authorized to publish the three candidate HTML files and native-qa.json together to the private results path assigned to its current job and live lock_id, using the scheduled worker's GitHub integration. It must not publish screenshots or evidence-package files. The validator Actions job owns the evidence package and artifact upload; the separate finalizer Actions job owns completion. The worker cannot create or upload Actions artifacts. This publication does not deploy or overwrite a business website.
## Queue ownership

Use the single global lock procedure in
[`worker-lock-protocol.md`](references/worker-lock-protocol.md). Store its
`lock_id` in the local run checkpoint and preserve it through retries and
continuations. Workers may replace an expired lock for the same current
assignment with a fresh UUID through the atomic lock update; the verifier
removes the current lock after verified completion. Workers never clear or
extend a lock.


Four-file upload, per-file integrity verification, retry, and response handling are defined in [the evidence contract](references/evidence-contracts.md); runtime recovery is defined in [the runtime matrix](references/chatgpt-runtime-capability-matrix.md). Workers must not pause, resume, disable, or reschedule the recurring automation; any automation change requires explicit user authorization.
