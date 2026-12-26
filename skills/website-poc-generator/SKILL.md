---
name: website-poc-generator
description: Generate exactly two source-grounded standalone HTML website proof-of-concept pages (Forty and Story) for a small business and assess them with static checks and browser QA available in the active ChatGPT session.
---

# Website POC Generator

## Refresh instructions before queue work

At the start of every queued production invocation, before reading the inbox,
checking or acquiring a lock, creating a run directory, researching, or
generating anything, resolve the current commit at
`hometownredesign/git-content:chatgpt-worker` exactly once. Fetch the
following complete instruction set pinned to that same commit:

- `chatgpt_worker/STAGGERED_DAILY_WORKER_TASK.md` (scheduled entrypoint)
- `chatgpt_worker/GENERATION_WORKER_CONTRACT.md`
- `skills/website-poc-generator/SKILL.md` (this canonical installed skill)
- `skills/website-poc-generator/references/evidence-contracts.md`
- `skills/website-poc-generator/references/chatgpt-runtime-capability-matrix.md`
- `skills/website-poc-generator/references/worker-lock-protocol.md`
- `skills/website-poc-generator/references/recovery-procedures.md`
- `skills/website-poc-generator/references/source-research.md`

Use the explicit authenticated GitHub REST branch-resolution and
recursive-tree procedure in
`chatgpt_worker/STAGGERED_DAILY_WORKER_TASK.md`: call the generic connector
`fetch` operation for the `/branches/chatgpt-worker` endpoint and pin its
`commit.sha`. Fetch that commit's metadata from
`/git/commits/<commit.sha>`, read its root `tree.sha`, then request
`/git/trees/<tree.sha>?recursive=1`. Require the recursive tree response's
`sha` to equal the root-tree SHA from commit metadata—not the commit SHA—
and require `truncated: false`. Compare all eight required paths and blob
SHAs against that tree. A failed file-fetch or commit-search operation does
not establish that branch/tree metadata is unavailable. The entrypoint
contains the exact API URLs, fallback order, byte-verification method, and
stop conditions; follow it rather than improvising a retrieval strategy.

Follow the fetched files, not cached skill text, an installed older copy, a
previous invocation's local copy, or saved task instructions that disagree.
Re-read the fetched entrypoint, contract, skill, and applicable references as
the authority for this invocation. Record the pinned branch and commit SHA,
tree completeness, and each verified path/blob SHA in the run checkpoint.

Do not begin production or modify private queue state unless the branch head,
complete non-truncated tree, all required paths, and every fetched file's
blob SHA have been verified. A single route failure requires the documented
authenticated fallback, not an immediate stop. Stop only for a genuinely
unresolved branch/tree retrieval, a required path absent from the complete
verified tree, or a content/blob-SHA mismatch. Report the exact endpoint,
path, pinned commit, expected/actual SHA, and error. Never fall back silently
to stale instructions.

This refresh runs automatically at the start of every scheduled or manually
invoked worker run. Skill and validator-repair updates on `chatgpt-worker`
therefore take effect on the next invocation without sending individual
workers prompts or account-specific reminders.
Private queue documentation retrieval is governed by the scheduled
worker entrypoint's **resilient private documentation retrieval** procedure.

**Private-repository tool routing is mandatory:** use the authenticated
GitHub connector's repository/file, Git data, and fetch operations for
`git-content-private`. Do not use Web Search, public web retrieval, or an
unauthenticated browser/web fetch as a substitute for the connector. If using
the documented GitHub Contents API or raw-content URL fallbacks, invoke those
URLs through the authenticated GitHub connector's fetch operation, pinned to
the already resolved private branch head. A 404 from a web route, unsupported
route, or single connector operation is only that route's failure; it does not
establish missing files or repository permission failure. Continue with the
remaining supported authenticated connector routes and compare exact bytes
with the verified tree blob SHA.

Classify the observed result precisely:
- **Route failure:** one retrieval method failed; continue fallback attempts.
- **Missing documentation:** the exact required path is absent from a complete,
  verified tree at the resolved head.
- **Authentication/access failure:** the authenticated connector cannot read
  the repository or its branch/tree, not merely one file route.
- **Integrity failure:** content was returned but does not match the expected
  tree blob SHA; stop before production state or writes.

Never describe a route failure as a permission problem without evidence from
the authenticated repository/tree access itself.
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

## Recurring worker schedule is immutable

The recurring Website POC worker schedule is not part of the worker's task
state and must never be managed by a worker. This rule is unconditional and
applies after **every outcome**: success, partial success, failure,
blocked/preflight failure, API or connector error, claim conflict, timeout,
or an invocation that cannot find eligible work.

- Never pause, disable, stop, cancel, delete, skip, snooze, or reschedule the
  recurring task.
- Never edit its recurrence, enabled/paused state, next-run time, or any other
  scheduler setting.
- Never call a scheduler or automation control to change, suspend, or restore
  the schedule. Do not pause it and do not attempt to resume it; leave schedule
  management entirely outside the worker.
- A successful job return ends only the current invocation. It does not mean
  the recurring task is complete; the next scheduled invocation must remain
  enabled and run normally.
- A failed or blocked invocation ends only that attempt. Report the precise
  outcome and recovery state, preserve the assignment/lock according to the
  applicable ownership and recovery rules, and allow the next scheduled
  invocation to run normally.
- Do not condition schedule behavior on whether work remains in the inbox,
  whether the current job was returned, or whether an error occurred.

The worker may stop the **current invocation** when a documented safety
condition requires it (for example, another worker owns an unexpired lock).
That is not permission to stop or alter the recurring schedule. Only a
separate, explicit user request to change the scheduler outside the worker
authorizes schedule management.

## Blockers are run-scoped; scheduled execution is never gated by prior outcomes

A blocker is an outcome for **one invocation only**. It is not a schedule
state, a queue-wide stop flag, or permission to suppress later invocations.
This rule applies to every blocker, including documentation/integrity
failures, unavailable tools or runtimes, quota/rate limits, authentication or
connector errors, lock conflicts, lost ownership, unsafe candidate content,
validator failures, publication/read-back failures, and timeouts.

- Stop only the current invocation at the applicable hard gate. Record the
  blocker category, exact evidence/error, last verified phase, preserved
  artifacts/object IDs, ownership state, and the precise safe resume point.
- Never translate a run failure into a scheduler pause/disable, recurrence
  edit, skipped occurrence, cancellation, snooze, or a persistent
  "do-not-run" flag. Never create or update a marker whose purpose is to
  suppress future scheduled invocations.
- Do not ask the scheduler, dispatcher, or another automation to stop future
  runs. Do not call automation controls to pause or later resume the task.
- Every later scheduled invocation must start independently: refresh the
  current branch-head instructions, inspect live assignment/job/lock state,
  perform fresh preflight, and classify the then-current condition. A prior
  run's blocker is diagnostic context only; it is never by itself a reason to
  skip the new invocation.
- Preserve queue state according to the lock and recovery protocols. Leave an
  unclaimed assignment available when preflight fails before lock acquisition;
  never clear or replace another worker's unexpired lock; resume/reclaim only
  under the documented ownership and expiry rules. Do not mark a job complete
  or advance the inbox to hide a blocker.
- If the same deterministic blocker still exists, the next invocation may
  reach the same safe stop again after its own fresh checks. That is acceptable:
  the scheduled invocation still ran, recorded the current evidence, and left
  future scheduled invocations enabled. Fixing the underlying blocker is a
  separate repair; disabling the schedule is never the remedy.
- A terminal status such as BLOCKED, FAILED, or PARTIAL belongs only to the
  current run/job record. It must not be interpreted by the scheduler as
  "pause future runs" or "do not dispatch the next scheduled occurrence."

The only exception is a separate, explicit user request to change the
recurring schedule itself. Such a request is outside the worker workflow and
must not be inferred from any run result.

## Invocation intent

Classify the current invocation before acting:

- **Scheduled production invocation:** When this skill is invoked by the user's
  enabled recurring `Website POC Worker` task, that scheduled invocation is
  authorization to process one live assigned job under this skill. Refresh
  instructions, inspect the current inbox and job, complete the read-only runtime and GitHub tool/schema
  preflight, acquire or resume the matching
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


## Mandatory documentation-to-assignment transition

**Verified instructions are not a completed production preflight.** In a
queue-backed scheduled production invocation, finishing public instruction
integrity checks and private queue-documentation/schema checks must transition
directly to live assignment inspection. Do not return a preflight-only or
status-only report at this boundary.

Immediately after the required public and private documentation gates pass:

1. Read the branch-pinned
   `private_automation/queue/generation/current-todo/assignment.json`
   from `hometownredesign/git-content-private:chatgpt-worker` using the
   authenticated GitHub route and the verified private branch/tree evidence.
2. Validate the assignment against the freshly retrieved assignment schema.
   Record the exact assignment status, `job_id`, `customer_key`, source
   commit/head, path, and blob SHA in the run checkpoint before proceeding.
3. If the assignment is absent, report `NO_ASSIGNMENT` and end this
   invocation without acquiring a lock. If it is present but not
   `assigned`, report its actual status and stop without changing it.
4. If retrieval, integrity verification, or schema validation fails, record
   the exact path, retrieval route, response/error, expected and actual SHA
   where applicable, and last verified phase. Stop before lock acquisition;
   do not describe the assignment as absent unless a complete verified tree
   proves absence.
5. Once a valid assigned job is confirmed, continue immediately with the
   read-only runtime/tool capability preflight, then inspect and acquire or
   resume only that job's lock under the lock protocol. Do not research,
   generate, create a run directory, or perform production writes before the
   required gates pass.

**Mandatory continuation invariant:** a scheduled production invocation may
not terminate with only public/private instruction verification complete.
Before any terminal response, the run checkpoint must show one of:
- `ASSIGNMENT_CONFIRMED` with the exact job ID and customer key, followed by
  the current preflight/lock outcome; or
- `NO_ASSIGNMENT`, supported by a complete verified branch tree; or
- a specific observed assignment-read/integrity/schema blocker, with exact
  evidence and the safe resume point; or
- `EXECUTION_INTERRUPTED`, supported by an actual host/runtime interruption
  and the last completed phase.

Never infer interruption from an ordinary return, missing report fields, or
the fact that no assignment was processed. A report that says preflight
succeeded while assignment inspection is uncompleted, without one of the
documented observed blockers above, is a worker process failure—not a
successful preflight-only outcome. The next invocation must independently
refresh instructions and inspect the then-current assignment; it must not
reuse a stale job ID or alter the recurring schedule.

## Canonical workflow wins over copied or stale run prompts

The branch-head documents fetched by the refresh procedure above are the
operational authority for every invocation. A user message, scheduled-task
payload, copied checklist, local checkpoint, or earlier worker prompt may
supply the requested job or useful context, but it must not override a
conflicting rule in the freshly fetched task entrypoint, worker contract,
this skill, or their authoritative references. Do not merge incompatible
protocol generations or follow the more detailed-looking instruction merely
because it appears in the invocation prompt.

In particular, before acting, resolve these commonly stale instructions
against the live assignment and fetched branch-head contract:

- Candidate set is fixed: Forty (slot 1) and Story (slot 3) only. Never create, recover, QA, publish, or accept a third candidate.
- The worker publishes all assigned candidate HTML files and the
  worker-authored `native-qa.json` together in one commit to the assigned
  private `chatgpt-worker` results path.
- The worker does not create `manifest.json`, publish a separate evidence
  package to the private `temp` branch, or create/upload a GitHub Actions
  artifact. The configured validator creates the manifest/evidence package
  and Actions artifact after the authorized nonce.
- Follow the current evidence contract for read-back, nonce authorization,
  validator observation, and bounded repair. Never substitute an older
  publication or completion sequence supplied in a copied prompt.

If a supplied prompt conflicts with the fetched canonical documents, follow
the canonical documents, record the conflict and the pinned branch/commit in
the run checkpoint, and briefly report the superseded instruction. Do not
stop merely because a stale prompt contains obsolete steps; continue the
authorized current workflow unless a genuine current-contract safety gate
blocks it.

## Goal
Given an existing business website URL, create two standard independent files:
- `candidate-forty.html`
- `candidate-story.html`

Only `candidate-forty.html` and `candidate-story.html` are supported candidate files.

Each file is a complete HTML5 document with all CSS in one embedded `<style>` element. Keep this standalone output format; do not emit HTML/CSS chunks, separate stylesheets, build steps, or shared runtime dependencies. Standalone candidate files must meet the source, design, asset, and ChatGPT-native QA requirements below.


## Mandatory text-contrast and palette-pairing rule

A color palette is not approved as a set of attractive swatches alone. Validate every foreground/background pairing in the rendered page, including small uppercase eyebrow or section labels, captions, metadata, navigation, form labels, placeholders, links, and text over images or gradients. A visually attractive accent may be used for borders, icons, or decoration while remaining unsuitable for small text.

- Meet WCAG 2.2 AA contrast: at least 4.5:1 for normal text and 3:1 only for qualifying large text (at least 24 CSS px regular or 18.66 CSS px bold). Do not treat letter spacing, uppercase styling, font family, or visual prominence as an exemption.
- Measure the actual rendered colors after opacity, overlays, gradients, image treatments, and state styling are applied. For text over images or variable backgrounds, ensure the contrast threshold holds across the complete text area; add or strengthen a stable overlay/surface when necessary.
- Keep semantic palette roles, but choose accessible pairings per role. On dark green or other dark surfaces, do not use muted/low-luminance gold for small labels. Use a substantially lighter gold/cream or a light neutral that meets 4.5:1; reserve muted gold for non-text accents.
- Never reduce readability to preserve palette purity. If a pairing fails, adjust the foreground shade, background shade, or a local backing surface while preserving the overall brand direction.
- Review every text role at desktop and mobile sizes and in relevant hover, focus, active, and disabled states. Disabled controls are not exempt from readable-text requirements when they communicate necessary information.
- Record contrast failures with the affected text role, foreground/background colors, measured ratio, required ratio, and repair. A candidate must not receive a visual-quality PASS while a visible text pairing fails.

## Fixed candidate set

Every run creates exactly two candidates: Forty (slot 1) and Story (slot 3). Landed is retired and unsupported. Do not generate, accept, recover, validate, or publish a Landed candidate, even if stale assignment data or copied instructions mention it.

## Inputs
Required: existing business website URL. If absent, ask only for the URL before proceeding.

### Root/www hostname equivalence
The queued website URL and evidence `source_url` may use either the root hostname or its conventional `www.` alias. Treat `example.com` and `www.example.com` as the same business host for hostname validation, case-insensitively and without a trailing DNS dot. This equivalence is deliberately limited to the exact pair: do not accept arbitrary subdomains such as `shop.example.com`, lookalike domains, or a different registrable domain. Preserve the original full URLs in evidence; do not rewrite source URLs merely to make host validation pass. The GitHub Actions evidence validator applies this rule authoritatively.

Optional: business name when unclear; additional source URLs or user facts; output directory or naming preference. Reuse facts already provided in the conversation; do not ask the user to repeat them.

For queue work, follow the ordered worker lifecycle in [the generation worker contract](../../chatgpt_worker/GENERATION_WORKER_CONTRACT.md). The [single-lock protocol](references/worker-lock-protocol.md) is authoritative for assignment ownership, lock identity, lease, resume, reclaim, and fencing. The [evidence contract](references/evidence-contracts.md) is authoritative for candidate/QA-report publication, local QA artifacts, digests, retries, and nonce. The worker cannot create GitHub Actions artifacts and must not call the Actions artifact API. The worker publishes the submitted candidate HTML files (Forty and Story only) and worker-authored `native-qa.json` to the private `chatgpt-worker` results path. After the nonce, GitHub Actions independently validates every submitted candidate and the QA report, creates and uploads the evidence package as a seven-day Actions artifact, and passes it to a separate finalizer Actions job. The finalizer downloads the artifact and revalidates the live assignment and lock before completion. The private `temp` branch is not used by this protocol. A standalone skill run without queue context may omit queue identifiers.

## Workflow

Use the following compact sequence. Open linked references at the phase where they apply; do not load every detailed reference before preflight.

### 0. Preflight, generation, QA, and publication

The queue lifecycle is: **refresh instructions → confirm assignment → complete read-only runtime and GitHub tool/schema preflight → acquire/resume lock → generate and safety-check Forty and Story  → complete available native QA → generate and validate native-qa.json locally → publish every submitted candidate plus the QA report together in one checkpoint commit to private `git-content-private:chatgpt-worker` → verify candidate bytes and QA-report semantics → send nonce → existing GitHub validator and verifier**.

The worker creates exactly three publication files for a standard run in the same lock-scoped results directory:
- candidate-forty.html
- candidate-story.html
- native-qa.json

Every run publishes exactly these three files in one checkpoint: `candidate-forty.html`, `candidate-story.html`, and `native-qa.json`.

The worker generates native-qa.json from the exact final saved candidate bytes and QA actually performed. It includes the byte counts and SHA-256 values for each submitted candidate, the job and current lock identity, QA status, actual check outcomes, and an actionable improvement_log for every failed, blocked, unverified, or unmet quality finding. A PARTIAL report must not have an empty improvement_log when shortcomings exist. Do not claim PASS for checks that did not run and pass. The report is a worker deliverable; no separate GitHub Action is needed to create it.

**Exact template-attribution pre-publication gate (every submitted HTML file):**
Before publication, inspect the actual saved HTML bytes for each candidate independently. The required HTML attribution comment must begin with the literal, template-specific prefix:
- Forty: `<!-- Template attribution: HTML5 UP, Forty`
- Story: `<!-- Template attribution: HTML5 UP, Story`

The same HTML comment must also contain the exact strings `Creative Commons Attribution 3.0 Unported`, `https://creativecommons.org/licenses/by/3.0/`, and `No endorsement implied.`. A comment that merely mentions HTML5 UP or contains equivalent attribution in different wording is not compliant with the Actions check. A CSS comment does not substitute for the required HTML comment. Do not rely on visual review, a general attribution checklist, or a prior template/source note.

Implement this as a deterministic local string/pattern check against each final saved candidate, using its assigned slot/template; report the exact missing prefix or phrase. If any candidate fails, repair only its attribution comment, then rerun the check across every submitted final file. After any HTML edit, recalculate that candidate's byte count and SHA-256 and update the report. Confirm the committed read-back HTML still contains the correct exact prefix and required phrases before nonce handoff. Do not publish or signal while any candidate fails this gate. Do not add a failure to improvement_log as a substitute for correcting this mandatory template-attribution requirement.

**Mandatory pre-publication improvement-log reconciliation (hard gate):**
Do not write the improvement_log while QA checks are still being discovered.
First finish QA and all report normalization, then build a required-entry
ledger from the final report for all submitted slots. For every candidate
checks[] item whose status is not PASS or NOT_REQUIRED, require a distinct
improvement_log entry with candidate_slot equal to the exact normalized
slot_id and check equal to the exact, case-sensitive checks[].name. Matching
only the candidate slot, using a paraphrased check name, or logging a different
finding for that candidate does not satisfy the requirement.

Also derive the browser checks that the Actions compatibility normalizer
creates from browser_matrix; these are not optional just because they were
not explicitly present in the worker's original checks[] array:
- desktop -> browser_desktop_1440x900
- tablet -> browser_tablet_contact_768x900
- mobile -> browser_mobile_390x844
If a corresponding browser_matrix result is not PASS, or its measured
geometry is missing/invalid and therefore normalizes to a non-PASS status,
add an exact matching entry for that synthesized check name. If any viewport
has a non-PASS status or non-empty errors, also add the required
browser_viewport_and_interaction_matrix entry for that candidate. Do not
invent measurements or change a non-PASS result to avoid logging it.

For each candidate with any shortcoming (candidate status/static status,
failures/static_errors, viewport result, non-PASS check, or non-PASS
functional/visual/experience dimension), require at least one actionable
candidate-level entry. Each individual non-PASS/non-NOT_REQUIRED named check
still requires its own exact entry; a generic candidate-level entry never
substitutes for it. Every entry must carry a truthful non-PASS status,
category, severity, finding, and recommended_adjustment.

Run this reconciliation against the final serialized native-qa.json after
strict duplicate-key-safe parsing, not against an earlier in-memory draft.
Compute the required ledger and compare it with the actual entries using the
exact pair (candidate_slot, check). Publication is forbidden if the missing
pair set is non-empty. Print/save the missing pairs in the local checkpoint,
repair the report, serialize and parse it again, and repeat until the set is
empty. Perform the same audit again after committed read-back. This is a
worker-side contract check, not execution or recreation of the Actions
validator. GitHub Actions remains the sole executable authority after nonce
handoff. If it fails, use its actual diagnostic to update the report or
affected HTML as appropriate, rerun this full reconciliation, and only then
republish all submitted candidate files and native-qa.json and send a fresh authorized nonce.

Before acquiring or replacing the global lock, perform a **read-only capability preflight**. Confirm that the current session can read the live GitHub branch and required queue files, access the documented blob/tree/commit/ref tools and their complete schemas, create and verify a writable local output directory, and run Python for exact-byte hashing and duplicate-key-safe JSON validation. Also inventory the actual Files capabilities needed by the documented Base64 bridge: local-file upload/staging, staged-file listing or lookup, and exact text read-back. Record the exact available tool names and schemas, or mark each capability unavailable. This is inventory only: do not create a test file, temporary folder, test blob, or synthetic GitHub write before lock acquisition.

**Publication-route decision:** use direct Base64 create_blob first. If the exact argument is truncated, cannot be passed intact, or exceeds a payload limit, use the Files Base64 bridge only when its upload and read-back operations were confirmed available in this session. Do not assume that a generic Files search/read capability can upload local content, and do not claim the bridge was attempted when it was not. If either required bridge operation is unavailable, record FILES_BRIDGE_UNAVAILABLE with the missing operation/tool and proceed only with another route explicitly authorized by the live evidence contract; do not invent a third route, manually reconstruct/split payloads, or switch to UTF-8 text. If no authorized route remains, preserve all verified local work and Git objects, make no partial candidate-and-QA commit, send no nonce, and follow the lock protocol's safe release/expiry rules.

**Do not create test blobs or temporary Files folders before acquiring the lock.** Tool inventory does not prove authenticated write permission; the first real candidate blob creation under the acquired lock is the production capability test. Git blobs created before a tree/commit are unreferenced and harmless; preserve their returned SHAs and resume from them if a later operation fails. Never acquire a lock before the read-only preflight passes or hold a lock merely to repeat a synthetic test.

For each of the three deliverables (Forty, Story, and native-qa.json), maintain the evidence-contract per-file publication ledger in evidence/run-state.json. Record raw byte count, SHA-256, Base64 character count and digest (never the payload), attempted route, exact operation, state (LOCAL_VERIFIED, TRANSFER_VERIFIED, BLOB_VERIFIED, or COMMIT_VERIFIED), returned blob SHA when present, exact exception/API response, and next recovery action. Distinguish NOT_ATTEMPTED, CALL_CONSTRUCTION_ERROR, FILES_BRIDGE_UNAVAILABLE, and actual GitHub API failure. Never advance a state based on an attempted call alone. Preserve successful blob IDs and resume each file from its last verified state; never regenerate verified candidates to solve a transfer problem.

If an actual GitHub write fails after lock acquisition, classify the exact operation and response, preserve completed local work and successful Git object IDs, and follow the bounded recovery in [the evidence contract](references/evidence-contracts.md). Do not infer that all GitHub publication is unavailable from one failed route or call-construction error. Files throttles and cleanup failures never invalidate a successful direct GitHub route.

Generate the final submitted candidate HTML files and worker-authored native-qa.json locally. Publish every submitted candidate file and native-qa.json together in one tree and one commit to the assigned lock-scoped path in private git-content-private:chatgpt-worker. The evidence contract is the sole authority for Base64 transport, byte/hash/blob verification, JSON semantic validation, atomic commit/ref update, bounded retries, recovery, and nonce authorization. Do not duplicate those mechanics here.

After publication, read back every committed candidate file and native-qa.json and verify exact HTML bytes plus the QA report's Git blob identity, duplicate-key-safe parsing, semantic equality, schema, job/lock identity, candidate references/digests, delivery-safety attestations, and improvement-log completeness. Preserve successful Git object IDs and resume from the last verified operation. Never split the candidate-and-QA checkpoint, regenerate already verified candidates because a later stage failed, or send the nonce before committed-file verification and live ownership revalidation.

Temporary Files Library staging is optional fallback housekeeping only. If used, cleanup is best-effort; record failures in the local checkpoint and continue the authorized lifecycle. Cleanup is never a publication, ownership, or nonce gate.

The worker's local screenshots and other diagnostic artifacts remain local-only. They are not part of the candidate-and-QA publication set. The worker's QA report records what was actually checked; the GitHub validator independently certifies the committed bytes and report consistency. Visual, experience, browser, and other non-safety quality findings may produce PARTIAL, but they do not block delivery when all submitted candidates pass delivery-safety checks and the submitted HTML files pass exact-byte verification and the QA report passes semantic read-back verification. Delivery-safety failure, invalid ownership, missing files, report inconsistency, or unverifiable bytes blocks nonce delivery.

Do not infer capabilities from a prior invocation. Before source research, create a fresh writable output directory and perform one marker write/read/delete. Check Python, Playwright, and worker-installed native Chromium once using the explicit executable-path procedure in the runtime matrix; never launch Playwright's managed browser for worker-local QA. In queue mode, follow the single-lock workflow in references/worker-lock-protocol.md. For publication, retries, and response handling, follow references/evidence-contracts.md; for runtime recovery, follow references/chatgpt-runtime-capability-matrix.md. Perform in-session QA using references/qa-requirements.md, with short phase-specific Python cells. Validate QA code; distinguish harness errors from candidate failures; checkpoint results per candidate and viewport; and rerun affected checks against exact saved bytes after corrections. Screenshots are local QA artifacts only; never upload them or treat them as publication deliverables.

### Access failures: recover and continue

Do not treat a blocked website, unavailable Web Search tool, or failed remote-image load as an automatic stop for the run. Follow the bounded fallback in [source research and contact rules](references/source-research.md), including its **Primary-site outage: minimum viable source basis** procedure. Record which routes were actually tried, open and capture secondary sources, and use only facts supported by the assignment, explicit user-provided facts, or captured sources. Omit unknown services, locations, contact details, claims, and form fields; never fill gaps with guesses.

**A primary-site access failure is not a generation gate.** Errors such as ERR_BLOCKED_BY_ADMINISTRATOR, DNS failure, timeout, TLS failure, or a failed browser/web route describe the access path; they do not establish that the business lacks usable source information. Do not stop after one failed primary-site request or one secondary lookup. Do not require the source website's branding, complete service catalog, contact form, or image assets to be available before creating candidates.

**Minimum source-content threshold:** once the assigned business identity and at least one business activity/category are supported by an opened credible secondary source or explicit user-provided facts, generate all submitted candidates. One credible opened listing may be enough for broad category-level copy; corroborate when practical, especially for ambiguous identity or conflicting contact details. Do not invent specific services, project types, equipment, service areas, credentials, years, prices, guarantees, staff, testimonials, or outcomes. If only the assigned name is known and no credible source or user fact establishes what the business does—or credible sources materially conflict so that even category-level copy would be unsafe—then and only then may the worker declare a source-content blocker. The blocker must identify the exact missing fact/conflict and list the exhausted research routes; “website inaccessible” alone is never sufficient.

A source-fidelity limitation is not a delivery-safety failure. If contact details or form behavior cannot be verified, omit them, do not invent a form or endpoint, mark contact/form status UNVERIFIED, and continue. If source coverage is limited, disclose that limitation in native-qa.json and its improvement log. Do not claim source-site or form parity that was not established.

A source URL or category fallback already allowed by the image policy remains usable when this runtime cannot fetch it; do not require `naturalWidth > 0` or pixel inspection before generating. Image bytes, pixels, relevance, and resolution may remain UNVERIFIED, but this does not waive the six-image sourcing requirement. For source-site image gaps, use relevant photographs from Pexels or Unsplash under the project's provider-level standard free-use license assumption. Do not perform per-photo license/terms research or make it a delivery gate. Record provider, photo page, exact asset URL, and creator when displayed. If a relevant image cannot be found after trying both providers, record the actual image-count shortfall; do not substitute CSS panels, unrelated photos, or template demo imagery and describe the candidate as image-complete. If remote images cannot be rendered in this runtime, classify screenshots as layout-only and continue other required checks.

Distinguish **continue-work limitations** from **hard stops**. A failed optional source or image route means record the limitation and continue. A transient Python/tool-service error uses the bounded recovery in the runtime matrix; do not abandon completed work or rerun the same failed request unchanged. A changed assignment, competing unexpired lock, or unavailable output storage blocks production writes. If the minimum source-content threshold above is met, do not stop before candidate generation merely because primary-site content, branding, contact behavior, or image verification is unavailable. Forty and Story plus the worker-generated native-qa.json are the standard candidate delivery set; Only Forty and Story are included in the candidate set. Visual, experience, browser, source-fidelity, and non-safety static QA findings must remain visible but must not block a safe PARTIAL delivery. Never send the nonce unless all submitted candidate files and native-qa.json are committed together and independently read-back verified under their applicable rules, the assignment/lock is current, all submitted candidates pass delivery safety, and the report metadata and candidate digests match the committed HTML bytes.

### Mandatory end-to-end completion and recovery

Candidate HTML and QA report publication form one checkpoint, not separate
stages. The worker generates native-qa.json from the final candidate bytes
and QA actually performed, then commits it in the same tree/commit as the
submitted candidate HTML files.

The required sequence is: generate and safety-check candidates; complete
available QA; generate and validate native-qa.json; publish all submitted candidate files and native-qa.json
together; read back and verify every submitted candidate and the QA report; optionally clean up temporary Files
staging on a best-effort basis; revalidate live assignment/lock; send the nonce
once; confirm verifier completion from the authoritative job record.

Do not create a separate QA-finalizer workflow or poller/continuation worker:
the existing post-nonce workflow has a distinct finalizer job. Do not omit
native-qa.json from the candidate commit or publish it in a later commit. Do
not send the nonce after only the HTML files are committed.

Preserve verified blob SHAs and commits. If a candidate is repaired, update
its report digest and republish the complete candidate-and-QA set in one new
checkpoint commit under the current lock. If publication fails, preserve
successful Git objects and resume from the last verified object; do not
regenerate already verified candidates. Never write into a stale
lock-scoped directory.

The post-nonce GitHub Actions validation job independently retrieves and
certifies the three committed files. It verifies byte counts, SHA-256 values,
Git blob identities, report schema, job/lock identity, candidate digest
references, delivery-safety attestations, and improvement-log completeness.
It then generates the manifest and uploads the evidence package as a seven-day
GitHub Actions artifact. A distinct finalizer job downloads the artifact,
rechecks the private commit and live assignment/lock, and completes the fenced
job. The validator does not modify the committed native-qa.json. It may create a separate Actions-owned image-provenance.json containing normalized source-type findings and warning-level provenance gaps; see the evidence contract.

While ownership is valid, keep working through safe, required phases. If the
invocation is interrupted, preserve the checkpoint and let the next authorized
invocation resume the same job after revalidating assignment and lock. Stop
production writes immediately if ownership changes or expires.

After nonce publication, follow the bounded read-only Actions
observation and validator self-repair procedure in the evidence contract.
Inspect only the exact run associated with this job, lock, checkpoint commit,
and nonce; never dispatch, cancel, rerun, modify workflow state, create
artifacts, or write queue/finalizer state. If the validator reports a
repairable checkpoint defect, use its actual annotations/logs and the
evidence contract's bounded retry procedure. The finalizer remains the sole
authority for job completion and lock/inbox cleanup. The final response must
state the exact furthest verified phase.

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
`hometownredesign/git-content-private` repository on branch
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
    "repository": "hometownredesign/git-content",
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

**Mandatory phase progression:** Keep the local run-state ledger current for image sourcing and provenance, candidate generation, native QA, QA-report validation, checkpoint publication, committed read-back, nonce handoff, and verifier observation. After each phase, proceed to the next required phase in the same invocation; do not return a progress-only report while a safe required phase remains. Once both candidates have complete six-image sets sourced from business-owned imagery and/or Pexels/Unsplash under the provider-level workflow policy, and pass delivery safety, finish QA and the report audit, then publish the three-file checkpoint immediately. Do not let optional visual polish, repeated broad research, or best-effort cleanup delay publication. Capture supported QA evidence within the QA phase, but do not wait for unavailable screenshot pixels. A safe PARTIAL quality result is publishable under the evidence contract; an incomplete six-image set or other delivery-safety failure is not. Local HTML drafts are not a published checkpoint.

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
itself. The worker is expected to generate the submitted candidates, complete
available QA, publish the candidate-and-QA checkpoint, verify read-back, and perform
the authorized nonce handoff, subject only to the explicit safety and
ownership gates below.

If a previous runtime's local directory, candidate files, or checkpoint are
missing, enter the recovery decision below before generating anything. A
missing local copy is not evidence that the remote candidate is absent.

Use exactly one per-run `recovery_mode`:
- `RESUME_LOCAL`: local candidate bytes exist and match their recorded
  remote Git blob identities. Reuse those exact bytes and valid digest-bound
  QA only.
- `RECOVER_REMOTE`: one or more candidate blobs exist in the current
  lock-scoped remote results directory but their local bytes are missing or
  untrusted. Retrieve and verify those exact remote bytes before QA.
- `FRESH`: only for candidate slots with no valid recoverable local file and
  no candidate blob in the complete, branch-pinned remote results tree.

Before choosing a mode, revalidate the live assignment and lock, resolve the
current private results branch head, inspect a complete recursive tree, and
inspect all submitted candidate paths plus `native-qa.json` in this job's exact
lock-scoped directory. A failed single-file fetch is a route failure, not
proof that a candidate is absent. Establish absence only from a complete,
verified tree at the resolved head.

Make the decision per candidate slot, not all-or-nothing. Preserve every
verified local or remote candidate. If all remote candidates in the submitted set exist and
only `native-qa.json` is absent, select `RECOVER_REMOTE`: recover both
existing candidate files, run QA against those exact bytes, and create only the
missing report. Do not regenerate candidates merely because the prior
runtime, local output directory, screenshots, or local checkpoint disappeared.
Do not reacquire the same job merely to obtain a new run directory while the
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
all submitted candidates pass delivery safety, complete available QA, generate and
validate native-qa.json, then publish all submitted candidate files and native-qa.json together using the
ordering, per-file transfer procedure, bounded retry rules, and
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

The skill lifecycle is 2 initial slot attempts (Forty and Story) plus at most 2 targeted retries, one per failed slot. A quality-only PARTIAL result does not make an already delivery-safe slot eligible for regeneration.

### 1. Establish verified business inputs

**Required candidate image set — read the image policy before generating.** Every submitted candidate must begin generation with a six-image set. Prefer distinct, relevant photographs from the assigned business's existing website and other clearly business-owned source pages. If the source site does not provide six suitable images, fill the remaining slots with relevant photographs sourced from Pexels or Unsplash using the workflow in [image policy](references/image-policy.md). Each candidate must have its own unique hero image and at least three candidate-exclusive photographs in total, including that hero; candidate-exclusive means the image's canonical asset URL is not used by another candidate in the same run. The other images may be shared only when genuinely relevant and useful in each candidate. Never reuse the same photo under a different URL, crop, or query string to satisfy uniqueness. Do not use template demo photography, logos, icons, CSS textures, placeholders, or unrelated category imagery as photographs. Record the six selected images and their source provenance for each candidate. Do not quietly waive the image requirement: if a candidate cannot obtain six relevant, usable image assets, record the exact shortage and continue only under the image-policy exception procedure.

Follow [source research and contact rules](references/source-research.md) and [image policy](references/image-policy.md). Inventory source image references with discovered and canonical URLs, alt text, source page/section, and dimensions when available. Build the required six-image set for every submitted candidate before layout generation; prefer business-owned source images and use Pexels/Unsplash only to fill source gaps. Record provenance and reuse terms for every selected asset. Use canonical Wix original URLs in candidate HTML; do not embed image bytes. Preserve fact-level provenance and form fields, and never invent claims. If this runtime cannot retrieve or inspect remote pixels, report byte, pixel, relevance, and resolution evidence honestly as UNVERIFIED; that limitation does not excuse skipping source discovery, stock sourcing, or the six-image candidate set.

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

Create exactly one candidate for each supported slot: Forty (slot 1) and Story (slot 3). Reject any assignment that requests another template.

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

Before full QA, save and reread all submitted candidate HTML files. The worker's
hard gate is deliberately limited to safe, truthful delivery:

- Exactly two required files exist: `candidate-forty.html` and `candidate-story.html`; No third candidate file is permitted. Every submitted file is a complete standalone UTF-8 HTML5 document with an HTML document root.
- Each slot uses its assigned template's recognizable structural signature.
  The submitted files must be distinct and must not be generic copies with only changed titles or wording.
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
  absent from visible page content. The canonical HTML comment begins
  `<!-- Template attribution: HTML5 UP, {Template}` and includes
  `Creative Commons Attribution 3.0 Unported`, the exact license URL
  `https://creativecommons.org/licenses/by/3.0/`, and `No endorsement implied.`.
  Use the assigned template name in place of `{Template}`.
- Compute exact byte count and SHA-256 for each saved file. Record the values
  and verify them again immediately before publication.

This gate is not a design-score gate. Exact palette-token matching, pixel-level
image/crop review, precise hero geometry, CTA contrast measurements, menu
implementation details, and visual polish are QA findings, not reasons to
withhold the submitted candidates. Keep the assigned template identities and basic
readability, but record any shortcomings for later improvement. Correct only
delivery-safety defects or obvious, inexpensive defects that can be fixed
without risking delivery. Do not enter long repair loops for cosmetic or
experience improvements.

Record the four per-candidate delivery attestations in native-qa.json:
truthful source-grounded content, safe core contact actions, no unsafe
forms/file uploads, and standalone HTML document integrity. Each must be
supported by the worker's captured evidence. Publish all submitted candidates
immediately after this gate; do not wait for full browser QA.

For queue publication, follow the candidate-and-QA ordering and transfer procedure
in [the evidence contract](references/evidence-contracts.md). The worker
commits the submitted candidate HTML files and native-qa.json together.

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
Publish the report with the submitted candidates in one commit; the existing
post-nonce validator independently certifies the committed report and bytes.

**Mandatory QA status reconciliation (candidate and overall grades):**
Derive each candidate's grade from its complete recorded evidence only after
all QA for that candidate is finished. A candidate may be marked `PASS` only
when every required check actually performed for it is `PASS`, every required
viewport record is `PASS` with an empty `errors` array, every corresponding
`browser_matrix` result is `PASS`, and all three quality dimensions
(functional, visual, experience) are `PASS`. Delivery-safety checks must also
all pass. A single failed, blocked, interrupted, unverified, or otherwise
non-PASS required check or viewport makes that candidate at least `PARTIAL`;
non-empty viewport errors also make it at least `PARTIAL`, even if a nearby
summary or aggregate check says PASS. Never let an aggregate PASS override a
failed detail, and never infer a viewport PASS from a successful run or from
other viewports passing.

Apply the same consistency rule to the top-level `native_qa_status`: it may be
`PASS` only if every submitted candidate is `PASS` and all required report
checks and quality dimensions are passing. If any candidate is `PARTIAL`, the
top-level status must be `PARTIAL`. Keep delivery safety separate: a
non-safety viewport or quality limitation is a truthful `PARTIAL`, not a
reason to fail safe delivery. If a viewport failure is a genuine, inexpensive
candidate defect, make a targeted repair and rerun only the affected check
against the final saved bytes. If it cannot be safely repaired or the failure
is a harness/runtime limitation, preserve its actual non-PASS status and
errors, set the candidate/top-level grades to `PARTIAL` as applicable, and
add the exact required viewport and aggregate entries to `improvement_log`.
Do not edit QA metadata merely to make the validator pass, erase errors, or
claim a viewport passed without a successful rerun.

Before serialization, calculate candidate and top-level grades from the
underlying check, viewport, and dimension records; then validate that no
higher-level PASS conflicts with any lower-level non-PASS evidence. Repeat
this consistency check on the duplicate-key-safe parsed serialized report
and on the committed read-back report before nonce handoff. Preserve the
actual candidate HTML bytes; a report-grade correction alone must not trigger
candidate regeneration or unrelated QA reruns.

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

### 5. Publish the candidate-and-QA checkpoint and signal the verifier

Use [the evidence contract](references/evidence-contracts.md) as the sole
authority for candidate-and-QA publication, report integrity, and nonce authorization.

The worker generates native-qa.json locally after QA and validates its schema,
job/lock identity, candidate references, exact candidate byte counts and
SHA-256 values, delivery-safety checks, and improvement_log. It publishes
candidate-forty.html and candidate-story.html plus native-qa.json together in one tree/commit in the assigned private results
directory on `hometownredesign/git-content-private:chatgpt-worker`.
Never publish worker deliverables or verifier evidence to a private `temp` branch. The verifier keeps its evidence package in the Actions workspace and uploads it as a seven-day GitHub Actions artifact.
Verify all returned blob IDs; require exact read-back bytes for every submitted
HTML file and semantic JSON read-back for `native-qa.json` before sending the nonce.

The post-nonce GitHub Actions validation job independently checks the worker QA report and submitted candidate files from the pinned private results commit. It validates the report, compares each candidate's actual byte count and SHA-256 with the report, certifies delivery safety and improvement-log completeness, records the QA report's own byte count/SHA-256 in the evidence manifest, and uploads the evidence package as a seven-day Actions artifact. A distinct downstream finalizer Actions job downloads that artifact, rechecks its manifest and metadata, confirms the private branch still matches the validated commit, independently revalidates the live assignment and lock, and completes the fenced job. The worker does not create, upload, or manage the artifact or call an Actions dispatch API. After nonce publication, it may make bounded read-only observations of the exact matching Actions run, job status, annotations, and validator logs, solely to follow the bounded self-repair procedure in the evidence contract. Its only workflow trigger is the authorized opaque nonce update to `signal.json` on the existing `worker-evidence-ready` branch.

The worker report may record PASS only when it records
all required checks passing. PARTIAL is accepted when delivery safety passes
but one or more quality checks fail, are blocked, or remain unverified, and
the improvement_log accurately records the shortcomings. FAIL or BLOCKED,
unsafe delivery, invalid ownership, missing files, malformed report, or
HTML byte mismatch or QA-report semantic mismatch prevents nonce authorization. The worker sends the nonce once after all submitted candidate files and native-qa.json pass their applicable read-back verification and live ownership is current.

### 6. Save and report

Save every assigned standalone HTML candidate and the local run checkpoint in the run
output directory. Preserve the live assignment's job ID and current lock ID.
Never select or claim another job. For queue work, verify exact HTML read-back and semantic QA-report
read-back for the candidate-and-QA commit before sending the nonce. After nonce publication, actively observe the exact matching GitHub Actions run until its validator and finalizer outcomes are known. Use the nonce signal commit, private checkpoint commit, job ID, and lock ID to identify the run; never accept an unrelated run. Poll read-only run/job status up to 12 times, waiting approximately 15 seconds between observations while the run is queued or in progress. Inspect validator job results and logs if it fails; inspect the separate finalizer job and authoritative private job record if validation succeeds. Confirm QA verification only when the validator's candidate/QA validation and evidence-artifact upload succeed. Confirm job completion only when the finalizer succeeds and the authoritative job record is completed with assignment/lock cleanup. Do not treat nonce publication, run creation, discovery success, or artifact upload alone as completed verification. If the run remains queued/in progress or cannot yet be located after the bounded observation window, preserve the checkpoint and report VALIDATION_PENDING with the exact run/nonce/checkpoint identifiers; a later authorized invocation must resume observing that same run before sending any new nonce. Never send another nonce merely because the existing run is slow. If validation fails, follow the bounded self-repair procedure in the evidence contract using actual diagnostics. Do not dispatch, rerun, cancel, or manipulate Actions or alter queue/finalizer state. The public verifier owns job completion and lock/inbox cleanup. Report the actual worker QA result,
published paths, local-only deliverables, and exact blockers. Do not update
queue completion state, promote, deploy, or perform the `content-post` handoff.

## Completion gate

The queue delivery task reaches the nonce stage only when all submitted candidate files and the worker-generated native-qa.json are committed together, the HTML candidates pass exact byte/read-back verification, and the report passes semantic JSON read-back verification. The post-nonce validator Actions job independently certifies the candidate-and-QA publication and uploads the evidence artifact; a separate finalizer Actions job downloads it and revalidates the live lock before completion. The existing verifier must still confirm final job completion. Any post-publication candidate edit invalidates affected digests and requires a new candidate-and-QA checkpoint commit. Quality findings remain recorded for follow-up; they do not prevent PARTIAL delivery. Missing image pixels do not block delivery; record image_content_status as UNVERIFIED and do not claim image approval.

## Safe output rule

Standalone runs create local POC files only unless the user separately requests a repository write. A queue-worker invocation is authorized to publish the submitted candidate HTML files and native-qa.json together to the private results path assigned to its current job and live lock_id, using the scheduled worker's GitHub integration. It must not publish screenshots or evidence-package files. The validator Actions job owns the evidence package and artifact upload; the separate finalizer Actions job owns completion. The worker cannot create or upload Actions artifacts. This publication does not deploy or overwrite a business website.
## Queue ownership

Use the single global lock procedure in
[`worker-lock-protocol.md`](references/worker-lock-protocol.md). Store its
`lock_id` in the local run checkpoint and preserve it through retries and
continuations. Workers may replace an expired lock for the same current
assignment with a fresh UUID through the atomic lock update; the verifier
removes the current lock after verified completion. Workers never clear or
extend a lock.

### Mandatory expired-lock recovery

An expired lock for the still-current assigned job is a recoverable ownership
state, not an automatic terminal blocker. During an authorized scheduled
production invocation or explicit run/resume request:

1. Re-read the live assignment and job record and verify that both still
   identify the same job as `assigned`.
2. Re-read and verify the current lock from the same private branch head.
   Confirm that it is expired; do not infer expiry from a stale checkpoint.
3. Follow `references/worker-lock-protocol.md` exactly: create fresh,
   separate UUIDs for `worker_id` and `lock_id`, set the fixed 90-minute
   lease, preserve the complete repository tree, and use the non-forced
   compare-and-swap update against the observed lock.
4. Re-read the branch and lock after the update. Continue only after
   confirming the new lock commit is current and owned by this invocation.
5. If the assignment changed, another unexpired lock won, the compare-and-swap
   cannot safely complete, or tree preservation cannot be verified, stop
   writes and report the exact observed blocker. Never force the update,
   extend/delete the old lock, or alter the assignment or schedule.

A worker that merely looks up queue state, edits task instructions, or has
not been authorized to run must not reclaim a lock. An expired lock does not
authorize work by itself; the invocation must also be a scheduled production
run or an explicit user-authorized run/resume.


Assignment-driven candidate-and-QA upload, per-file integrity verification, retry, and response handling are defined in [the evidence contract](references/evidence-contracts.md); runtime recovery is defined in [the runtime matrix](references/chatgpt-runtime-capability-matrix.md). If direct Base64 tool-argument transport truncates or cannot be passed intact, use the mandatory Files Base64 upload/read bridge; do not switch to a large UTF-8 argument, manually reconstruct payloads, or stop while this documented fallback remains. Workers must not pause, resume, disable, or reschedule the recurring automation; any automation change requires explicit user authorization.

## Verifier compatibility and report contract

The production GitHub Actions validator is the sole executable authority
for candidate/QA validation after nonce handoff. The worker must prepare a
report that conforms to the canonical evidence contract and the documented
accepted report shape below, but must not retrieve or stage production
verifier implementation files as a pre-publication gate.

Do not fetch, download, stage, import, execute, test, or reproduce
`qa_compat.py`, `build_evidence_artifact.py`, `run_paths.py`, or the
production Actions compatibility test suite. Do not create a local
approximation of the production validator. Use the canonical skill,
evidence-contract reference, and runtime reference for worker-side report
auditing. After nonce handoff, observe the matching Actions validator and
finalizer and use their actual diagnostics for any authorized repair.

### Build the report to the verifier's accepted input shape

The committed report is the worker's original evidence, not the adapter's
normalized in-memory representation. Preserve truthful statuses and evidence.
At minimum, ensure it contains:

- Top-level schema_version: 1, non-empty run_id, job_id, lock_id, source_url,
  finished_checks: true, native_qa_status: PASS or PARTIAL, and
  delivery_status: VERIFIED.
- A top-level created_at or created_at_utc (either is accepted). Every
  supplied timestamp must be a non-empty, timezone-aware ISO-8601 date-time.
  If both are supplied, they must represent the same instant. Reject
  missing-both, null, empty, whitespace-only, malformed, or timezone-naive
  values. Do not impose a created_at-only rule.
- runtime_profile exactly chatgpt_native or browser_github_limited; this is
  the execution environment, not a QA grade.
- A top-level delivery_safety object with status PASS and a checks array
  containing passing entries for all four canonical IDs:
  truthful_source_grounded_content, safe_core_contact_actions,
  no_unsafe_forms_or_file_uploads, and standalone_html_document_integrity.
- Exactly two unique candidate_results: Forty and Story only. Each must
  carry the explicit canonical `slot_id` string and matching identity:
  - Forty: `slot_id: "forty"`, `template: "Forty"`, and
    `filename: "candidate-forty.html"`.
  - Story: `slot_id: "story"`, `template: "Story"`, and
    `filename: "candidate-story.html"`.
  Reject missing, null, empty, unexpected, or duplicate slot IDs. Do not use
  numeric queue slot values (1 or 3), display labels, filenames, or legacy
  aliases as substitutes for the literal normalized `slot_id`. Validate
  both records together and require the exact two-element slot set
  `{"forty", "story"}` before publication.
  Each record must also have delivery_status VERIFIED, candidate status PASS
  or PARTIAL, exact final HTML byte_count and sha256, a checks array,
  structured quality_dimensions, a delivery_checks array, static_check_status,
  failures and static_errors arrays, and viewports evidence. Each
  delivery_checks entry has a canonical delivery-safety name, status PASS,
  and a non-empty finding. The four names are truthful_source_grounded_content,
  safe_core_contact_actions, no_unsafe_forms_or_file_uploads, and
  standalone_html_document_integrity. Preserve actual candidate QA grade as
  PASS or PARTIAL; do not substitute native_qa_status for candidate status.
  Record actual viewport names, statuses, and error arrays; retain measured
  browser_matrix geometry.
- When static requirements actually pass, include the named
  `exact_saved_bytes_and_static_requirements` check as PASS. Include
  `failures` and `static_errors` arrays even when empty, and a valid
  `static_check_status`. Each viewport record uses `name` (desktop, tablet,
  or mobile), its actual allowed `status`, and an `errors` array. Every
  improvement_log entry must include a non-passing `status` (PARTIAL, FAIL,
  BLOCKED, or UNVERIFIED) in addition to candidate_slot, check, category,
  severity, finding, and recommended_adjustment.
- Each candidate's checks must include a delivery_safety record with
  status PASS and a non-empty summary. The summary must truthfully evidence
  source-grounded content, verified safe contact actions, and the absence of
  upload/file-upload controls. Because the production normalizer checks
  literal substrings case-insensitively, every candidate summary must contain
  `truthful`, `safe contact`, and either `no upload` or `no file upload`.
  Verify these exact phrases in each of the submitted candidate-local summaries;
  top-level attestations do not substitute for them. Include
  standalone_dependency_free_html with a summary explicitly stating there is
  one embedded stylesheet and no external stylesheet or script.
- Browser evidence must use the supported browser_matrix object with desktop,
  tablet, and mobile entries when those checks were performed. Each entry
  must record its actual status, exact viewport (1440x900, 768x900, or
  390x844), explicit horizontal_overflow: false, h1_visible: true,
  primary_cta_visible: true, numeric primary_cta_bottom_px, numeric
  contact_width_px and form_width_px, and integer field_count. Values must
  be measured, not invented. When the page intentionally has no form, record
  form_width_px: 0 and field_count: 0; do not fabricate a form or positive
  measurements. The current Actions normalizer requires positive form
  geometry, so affected viewport checks must remain UNVERIFIED and have
  matching improvement_log entries for each exact browser check name plus
  browser_viewport_and_interaction_matrix. Never fill measurements to force a pass.
- quality_dimensions must be an object with functional, visual, and
  experience; each is an object with an allowed status and non-empty evidence
  string. Plain strings are invalid.
- improvement_log must be an array. Every non-PASS/non-NOT_REQUIRED check,
  viewport shortcoming, and quality-dimension shortcoming must have an
  actionable matching entry using the normalized candidate slot and exact
  check name where applicable. PARTIAL with shortcomings cannot have an
  empty log.

The current adapter supports selected legacy aliases, but do not depend on
aliases when the canonical representation above can be emitted directly.
Normalization is in-memory only: never serialize adapter-mutated data back
over the worker's original report.

### Worker-side report audit; Actions-only executable validation

Before publication, perform the documented worker-side audit in
[the evidence contract](references/evidence-contracts.md). Strictly parse
JSON with duplicate-key rejection and verify the documented schema and
timestamp shape, exact live job/lock identity, approved runtime profile,
source-host match, exactly two candidate_results with the literal
canonical slot_id mapping (`forty` -> Forty / `candidate-forty.html`;
`story` -> Story / `candidate-story.html`), no missing/null/empty/duplicate
or unexpected slot IDs, exact candidate byte counts and SHA-256 digests,
delivery-safety attestations and required literal summary phrases, exact
template-attribution comments in the final saved HTML bytes, standalone
HTML/no-upload requirements, truthful QA statuses, structured quality
dimensions, and complete actionable improvement_log coverage.

Also audit every final candidate's machine-readable image ledger before
publication. For every Pexels or Unsplash record, require the exact
`photo_page` and a non-empty `rights_basis` describing the provider-level
workflow license assumption; retain the exact asset URL, source page, and
creator value (or `not credited on source page`) when available. Do not
require a terms URL, license-page review, or individual legal assessment.
Do not fabricate missing creator/source-page values. Missing creator or
source_page is recorded as a warning; missing source_type may be inferred
only from an allowlisted provider-owned asset/page hostname, otherwise it is
recorded as unknown with a warning. Required stock-photo page and rights
evidence remain hard requirements.

Run these deterministic report-field and saved-byte checks against the final
serialized `native-qa.json` and final HTML files before the three-file
checkpoint commit, then repeat the same checks against committed read-back.
This is a narrow schema/contract audit, not an implementation of the
production Actions validator. Keep Actions as the independent authority and
do not weaken its rejection criteria to accept malformed reports.

Do not fetch, stage, transfer, import, execute, or reproduce the production
Actions verifier locally. Do not run `_validate_qa`,
`build_evidence_artifact.py`, or the Actions compatibility regression suite
as a publication gate. Do not substitute a hand-written implementation of
the production validator or claim its execution. These are not worker-side
requirements.

Once all documented worker-side checks pass, publication may proceed:
publish all submitted candidate files and native-qa.json together in one checkpoint commit, verify committed
readback including exact candidate bytes, QA blob identity, duplicate-key-safe
semantic equality, schema, job/lock identity, candidate references/digests,
delivery-safety summaries, and improvement_log completeness; revalidate live
ownership; then send the normal nonce once. GitHub Actions is the sole
executable authority for authoritative validation after nonce handoff. If
Actions rejects the checkpoint, use its actual diagnostic to correct only
the affected report or HTML, republish the complete candidate-and-QA checkpoint,
verify readback, and send a fresh authorized nonce. Treat missing or malformed
canonical slot IDs as a worker report-contract defect: repair the report to
the exact Forty/Story mapping above, rerun the complete local report audit,
and preserve already verified candidate HTML when the finding is report-only.
Treat template-attribution omissions and missing rights/licensing evidence
as pre-publication contract failures. Image-provenance completeness gaps
(source_type, creator, or source_page) are warnings handled by the Actions
validator's separate normalized image-provenance artifact; do not block an
otherwise safe checkpoint or fabricate metadata to satisfy the warning. Do not resend the original
nonce; send a fresh authorized nonce only after the repaired complete
checkpoint has been committed and read back. Never weaken delivery safety,
fabricate evidence, or regenerate sound candidates to address a report-only
defect.

### Explicit same-customer retry handling
A deliberate requeue for a customer with a completed historical job must set both retry_of_job_id to the exact completed predecessor job ID and a nonempty requeue_reason describing the quality defect or requested regeneration. The dispatcher permits that queued record despite completed-customer suppression only when the referenced predecessor exists, is completed, and has the same normalized customer key. Ordinary duplicate intake records remain suppressed. Do not copy prior HTML or QA artifacts into the retry; it is a fresh Phase 1 generation assignment.


## Mandatory image sourcing, allocation, and validator handoff

The [image policy](references/image-policy.md), [source research](references/source-research.md), and [design system](references/design-system.md) define the required candidate-set image contract. This section is authoritative: no lower three-image check, fixed-pool-only sourcing rule, or image-free design substitutes for the six-image set. Pexels/Unsplash provider-level license acceptance is the workflow default; per-photo license research is not required.

Before writing candidate HTML, apply the **source-site-first selection gate** in [the image policy](references/image-policy.md). The actual selected assets must reflect the business's original photography wherever suitable images are available; source research that merely records URLs without using the photographs does not satisfy this requirement.

1. Inventory all practical first-party photographs across the accessible source pages and galleries. Do not treat the preparer's current limit of up to three passed source photos as the complete site inventory: continue the worker-side source-page inspection and recover additional original asset URLs where exposed. Preserve exact discovered URL, source page, stable media identity, alt text, discovery method, and observed rendition dimensions.
2. Allocate suitable source-site photographs to Forty and Story first, including hero and supporting sections. Use stock only for genuine gaps remaining after this source inventory and allocation. Do not choose stock over a relevant available source photo simply because the preparer did not include it in its three-photo handoff.
3. Use observed original/full-resolution URLs where available, applying only documented canonicalization such as the Wix rule in the image policy. Never guess or synthesize image URLs. Use selected source photographs in the rendered candidate HTML and label them `business_source` in the image ledger.
4. Record per candidate how many source-site photos were found, selected, and left unused (with reasons), plus how many stock/fixed-pool images filled remaining slots. If no suitable first-party photos are available for a slot, use the existing bounded Pexels-first/Unsplash-second process. Preserve image provenance and do not imply that source-site presence establishes ownership or a legal rights determination.
5. Continue with the existing six-image minimum, distinct heroes, and at least three candidate-exclusive photographs per candidate. Image bytes/pixels/resolution may remain UNVERIFIED when the runtime cannot inspect them; that does not waive source-first discovery, selection, or truthful reporting.

2. For every gap, perform targeted Pexels-first and Unsplash-second searches. Open the individual photo page to capture its identity and exact asset URL. Do not open license/terms pages or investigate individual licensing; the provider's standard free-use license is accepted by this workflow. A fixed fallback pool may supplement when useful.
3. Allocate the selected images across the Forty and Story candidates only. Each candidate receives at least six distinct photographs; every candidate has a different hero and at least three candidate-exclusive photos including its hero. Prefer fully distinct six-image sets.
4. Add the machine-readable `IMAGE-ASSET-LEDGER` JSON comment and `data-image-id` / `data-image-role="hero"` attributes exactly as specified in the image policy. The ledger must match the rendered image elements and their exact URLs.
5. Include the image-ledger and candidate-set integrity checks in the worker's local native QA. Inspect both final saved HTML files and their embedded IMAGE-ASSET-LEDGER records together. Verify ledger shape, exact rendered-image-to-ledger mapping, canonical URL uniqueness, stable photo IDs, at least six distinct photographs per candidate, different hero images, and at least three candidate-exclusive photographs per candidate including each candidate's hero. These are worker-side native QA checks; perform them directly as part of the existing local QA workflow.
6. Correct any image-ledger or candidate-set finding before publication. If the six-image count or candidate differentiation is incomplete, preserve safe work and report the exact missing image count and subjects. Missing per-image licensing research is never a failure.

Do not retrieve, stage, transfer, import, or execute `website-poc-generator/validate_candidates.py` as a separate publication prerequisite. Do not retrieve or execute the GitHub Actions validator locally. The authoritative post-submission validator runs in GitHub Actions after the evidence-ready nonce. Local native QA must still perform and record the image-ledger and candidate-set checks listed above; removing the script-execution prerequisite does not waive those checks. Local QA does not inspect remote pixels, guarantee image relevance, prove actual browser rendering beyond the checks actually run, measure resolution, or provide legal advice. Record those observations separately and honestly. Known runtime image-fetch limitations may leave load/pixel/resolution evidence UNVERIFIED, but they do not waive the six-image sourcing and candidate-set requirements.

## Mandatory execution-to-completion rule — no premature handoff

This section is an execution requirement, not a suggestion or reporting preference.
It applies to every authorized queued production invocation and takes
precedence over any generic instruction to summarize progress.

### Progress is not completion

A successful preflight, valid lock, completed research, completed image
ledger, saved HTML drafts, successful browser checks, or a locally generated
QA report is an intermediate checkpoint. None authorizes the worker to end
the invocation while a safe required phase remains. In particular, do not
return a progress-only response saying that validation, publication,
read-back, nonce submission, or verifier observation is still outstanding.

Once the two candidates and the worker QA report are ready, the worker must
actively execute the remaining workflow in this same invocation:

1. Complete local native QA against both final candidates, including the
   documented browser, interaction, image-ledger, candidate-set, and saved-
   byte checks. Do not retrieve or execute the GitHub Actions validator
   locally, and do not make execution of a checked-in validator script a
   separate publication gate.
2. Complete worker-side native-qa.json validation and all documented
   pre-publication reconciliations. The worker owns local QA and report
   integrity; GitHub Actions owns authoritative post-submission validation.
3. If a correctable local QA or report check fails, repair only the affected
   HTML or QA item, rerun the relevant local checks, and refresh candidate
   digests whenever HTML changes. Do not abandon the run after the first
   correctable failure.
4. When all hard publication gates pass, publish the exact three required
   files together in the assigned lock-scoped results directory and one
   checkpoint commit: candidate-forty.html, candidate-story.html, and
   native-qa.json.
5. Read back the committed files and verify exact candidate bytes/digests,
   QA JSON integrity and semantics, job/lock identity, and all required
   report/evidence relationships. A successful write response alone is not
   read-back verification.
6. Revalidate current assignment and lock ownership/expiry immediately
   before nonce handoff. If still authorized, submit the evidence-ready
   nonce. This is the trigger for the GitHub Actions validator; do not wait
   for a separate local execution of that validator.
7. Observe the GitHub Actions validator and finalizer outcome using the
   documented bounded polling/recovery procedure. If Actions passes and the
   finalizer confirms completion, the worker job is complete. If Actions
   fails, inspect its actual logs and artifacts, identify the specific
   defect, correct only the affected HTML or QA report, republish the
   complete three-file checkpoint, verify read-back, send a fresh nonce,
   and monitor the next run. Repeat the bounded repair cycle until success
   or a genuine hard stop. Report actual terminal results; never infer
   approval from nonce submission or a queued/running workflow.

### Retry and recovery before stopping

For transient connector/API errors, timeouts, rate limits, transport
truncation, or a failed supported retrieval route, follow the documented
fallback and recovery procedure. Retry with bounded backoff and verify the
resulting repository state before repeating a write. A single failed tool
call is not proof that the phase is impossible. Never repeat a non-idempotent
write blindly; first inspect branch/commit state and determine whether the
write already succeeded. If one route fails, try the documented alternate
route. If the local validator or report parser fails, inspect the actual
error, correct the input or use the documented runtime recovery, and rerun.
Do not invent errors, claim an attempt was made when it was not, or silently
skip a required phase.

### Hard-stop criteria are narrow and evidence-based

Stop production writes only when a current contract hard gate genuinely
prevents safe continuation, such as:
- the assignment no longer matches the requested job;
- the live lock is absent and cannot be safely acquired, belongs to
  another worker/job with an unexpired lease, or an expired same-assignment
  lock cannot be safely reclaimed under the single-lock protocol;
- the required repository/authentication capability remains unavailable
  after documented recovery;
- a required safety/integrity gate cannot be made to pass without
  fabricating evidence or weakening the contract; or
- the complete required image set cannot be sourced after the bounded
  Pexels/Unsplash process.

An expired or invalid lock is not permission to create or replace a lock
unless the current invocation's explicit authorization and live contract
allow that action. Never change assignment, schedule, queue state, or lock
ownership merely to force completion. If authorization is lost, stop writes,
preserve local work, and report the exact observed condition.

A PARTIAL visual, functional, or experience quality result is not by itself
a publication blocker when delivery-safety and all mandatory publication
gates pass. Record the shortcoming accurately in native-qa.json and its
improvement_log, then publish. UNVERIFIED remote image pixels, image loading,
or resolution are not blockers when the required image sourcing and local
native-QA image-ledger/candidate-set checks pass. Do not turn optional
quality observations into new hard gates.

### Required terminal accounting

Before ending any authorized queued invocation, compare the actual run state
against this phase ledger and explicitly account for every phase:
- assignment and live lock verified;
- Forty and Story generated;
- six-image set and image ledger checked as part of local native QA;
- local browser/interaction/native QA results recorded truthfully;
- native-qa.json worker-side validation and reconciliation passed;
- three-file checkpoint committed, or exact hard-stop reason;
- committed read-back verified, or exact hard-stop reason;
- nonce submitted, or exact authorization/validation blocker;
- Actions validator and finalizer/verifier observed, or exact still-running
  state and documented next observation.

Never describe the task as complete until the verifier confirms final
completion. Never describe it as merely “in progress” without identifying
the last completed phase, the next concrete operation, and the specific
observed blocker preventing that operation. Preserve all safe work and
continue every independent required phase that remains possible.

## Execution clarification — research must lead to production

This section resolves how to apply the image policy during a live queued run. It does not weaken image counts, candidate uniqueness, delivery safety, or validator requirements.

### Continue after research; do not return a research-only checkpoint

After the assigned business identity and at least one business activity are verified, source research is sufficient to begin candidate generation. Do not require every possible detail, every image pixel, or a perfect source-site form schema before proceeding. Use verified facts, omit unsupported claims, and record unknowns as PARTIAL.

A successful lock, runtime preflight, and business research are progress checkpoints—not terminal outcomes. Unless a listed hard-stop condition is actually observed, continue in the same invocation through image sourcing, candidate generation, available QA, publication, exact read-back, and nonce handoff. Never return a routine status report that merely lists those phases as “remaining.” Do not invent a runtime interruption, quota error, tool failure, or image-access limitation.

### Bounded image-sourcing procedure

**Execution rule for image recovery — do not stop at the first incomplete inventory.** The six-image requirement is a candidate-set requirement, not a requirement that the primary business website itself supply six photographs. A blocked primary-site browser route, inaccessible remote pixels, a failed image GET, or a preparer handoff containing fewer than six source photos is not evidence that the required images cannot be sourced.

Use this deterministic recovery sequence in the same invocation:

1. **Separate access from sourcing.** Record the primary-site browser error once with the exact route and error. Do not retry the identical blocked route unchanged. Continue with accessible same-site pages, source research already captured, and credible secondary sources. Do not spend time diagnosing the administrator block or treating it as a business-site outage.
2. **Inventory first-party photographs within bounded limits.** Inspect accessible source pages and captured image references. The preparer's three-photo handoff is not the inventory limit. Preserve exact observed URLs and provenance. If the site is blocked, inaccessible first-party inventory may be marked unavailable; do not let that prevent stock sourcing.
3. **Calculate the actual gap for both candidates together.** Build a single allocation matrix for Forty and Story. Track each candidate's six required slots, section/subject, selected photo identity, exact asset URL, source page, provider, and exclusivity. Use separate heroes and at least three candidate-exclusive photos per candidate. Do not count a duplicate photograph under another crop, rendition, URL, or query string.
4. **Search providers by missing subject, not by broad category repeatedly.** For each missing subject group, perform one targeted Pexels search pass, then one targeted Unsplash search pass. Open promising individual photo pages to capture the exact asset URL, stable photo ID when available, and displayed creator. A failed/unavailable provider is recorded once and immediately bypassed in favor of the other provider. Do not repeat an unchanged query or a failed image-byte request.
5. **Use permitted fallbacks in order.** Use a relevant fixed category-pool asset only as a supplement when dynamic results are unavailable or unsuitable. The category pool is not proof of visual relevance; describe its provenance accurately. Do not use unrelated images, template demo images, logos, icons, or decorative substitutes.
6. **Close the sourcing pass with evidence.** The allocation matrix must show at least six valid photographs per candidate, different heroes, and at least three exclusive photographs per candidate before the candidate set is considered complete. Record actual queries, provider outcomes, opened photo pages, stable IDs, and any remaining gap. Missing creator attribution when the provider page does not display one, unreviewed license pages, and unavailable remote pixels are not sourcing blockers.
7. **Start generation as soon as the sourcing contract is met.** Do not continue optional photography research, repeated broad searches, or pixel/load/resolution probing after the complete candidate allocation is ready. Generate Forty and Story in the same invocation, then complete native QA, publication, exact-byte read-back, nonce, and verifier observation under the existing lock.
8. **If a genuine image shortage remains, do not stop all work.** Only declare the image set incomplete after the bounded Pexels and Unsplash passes for the actual missing subjects and relevant fixed-pool check have been attempted or their unavailability recorded. Draft both candidates using the available verified assets, finish every safe independent static/native QA task, and preserve all work locally. Do not publish an incomplete six-image set or send the nonce. Report the exact per-candidate shortfall and evidence; do not claim that candidate generation was impossible merely because publication was blocked.

**No premature progress return:** a report that says photo research is “in progress,” “begun,” or “not yet verified” is not a terminal outcome. Continue the remaining bounded searches and production steps in the same invocation unless a concrete hard-stop condition is observed (assignment changed, lock lost/expired, output storage failed, explicit service quota, or insufficient verified business facts). A lock and preflight are checkpoints, not completion. If the worker must stop for a real hard stop, cite its exact stop code, observed response, last completed operation, and safe resume point.

For each assigned candidate set:

1. Inventory the business website and relevant first-party pages for usable photographs. Keep exact source-page and asset URLs; do not count logos, icons, graphics, or repeated crops as photographs.
2. Calculate the real gap to six photographs per candidate. Search only for the missing subjects, using targeted category-and-section queries. Search Pexels first, then Unsplash. Avoid repeating broad searches that return the same results.
3. For each selected stock photograph, open its photo page to capture the displayed creator (or `not credited on source page`), stable photo ID when available, and exact asset URL. Use Pexels/Unsplash under the provider-level standard free-use license assumption; no license/terms page review is required. Record the provider-level rights basis in the ledger without claiming individual terms were checked.
4. Use fixed category-pool assets as a supplement when relevant dynamic Pexels/Unsplash results are unavailable or unsuitable. Record their origin accurately; do not spend time locating individual terms pages.
5. Build the complete candidate-set ledger before HTML generation. Confirm at least six distinct photographs per candidate, different heroes, and at least three candidate-exclusive photographs per candidate. Prefer fully distinct image sets. Do not duplicate one photograph under alternate URLs or crops.
6. Keep image-pixel, remote-load, visual-subject, and resolution checks separate from provider selection. If the runtime cannot inspect remote pixels, mark those observations UNVERIFIED and continue; this limitation does not invalidate image sourcing.

Use bounded, purposeful search attempts: one targeted search pass per missing subject group on Pexels, then one on Unsplash; open promising photo pages only to capture image identity and asset URLs. If a provider is unavailable, record the observed error and move to the other provider. Do not spend the run repeating failed image GETs, Chromium probes, or broad searches already known to be ineffective.

### If the six-image requirement cannot be satisfied

Do not fabricate a ledger or mark an incomplete image set as passing. Preserve all verified source research, selected assets, candidate drafts, and checkpoint data. Record per candidate: required count, selected count, missing count, missing subjects, providers/searches attempted, and exact unavailable or unsuitable results. Never list absent license-page research as a blocker.

An incomplete six-image set is a delivery blocker, not a reason to abandon all work at the research stage. Finish every safe independent task that remains possible, including drafting candidates, static checks, and local QA. Do not publish a candidate set that fails the six-image contract and do not send the nonce. Return a precise BLOCKED status only after bounded searches across both providers and safe remaining work have actually been attempted. If the six-image contract is satisfied, do not delay publication for unverified remote pixel/load/resolution checks; record those as PARTIAL and proceed.

### Terminal-status evidence

Before returning PARTIAL, BLOCKED, or FAIL, explicitly report:
- candidate_generation_status and whether each assigned candidate was drafted;
- image sourcing status for each candidate, including verified/required counts;
- the actual Pexels and Unsplash searches and photo pages opened;
- the exact hard-stop code and observed evidence, if a hard stop applies;
- the last successful phase and all preserved artifacts;
- whether publication and nonce handoff occurred, and the exact reason if not.

“Image licensing research remains” is never a valid blocker. “Browser cannot load remote images” is not a reason to skip image sourcing. A valid terminal report must distinguish image selection/provenance from pixel inspection and must never treat one as evidence for the other.
