# ChatGPT-native candidates and evidence

This contract defines the worker's local QA artifacts and its only two queue-publication deliverables: the three candidate HTML files and final `native-qa.json`. The validator GitHub Action owns validation of those commits, manifest creation, evidence-package assembly/publication, and handoff to the existing verifier. The worker never assembles or publishes the final evidence package. Do not require external image review or an unrelated toolchain.

## Output files

Save these standalone documents at the output root:

- `candidate-forty.html`
- `candidate-landed.html`
- `candidate-story.html`
- `evidence/native-qa.json` as the final QA report. In queue mode, this is the only evidence-related file the worker publishes, alongside the three candidate HTML files.
- `evidence/index.md` as a local-only readable companion, generated from the JSON when useful.
- Candidate-specific viewport and contact screenshots as local-only QA artifacts. Capture and inspect them when supported; never upload them, include them in the worker's publication set, or imply that the validator Action can access local paths.
- `evidence/run-state.json` as a mutable local-only checkpoint; never upload it or include it in the server-generated manifest.

The checkpoint records the current `job_id`, `lock_id`, local output path,
last completed phase, `publication_capability` and the inspected tool/schema
or authorized bridge, `recovery_mode`, `candidate_generation_status`,
`first_candidate_saved`, and any `stop_code`. It also records each candidate's
path/byte count/SHA-256, publication status, and QA status at candidate-and-
viewport granularity. Keep a publication
ledger with one entry per worker-published file only: the three candidate HTML
files and final `native-qa.json`, including repository path, local byte count
and SHA-256, optional expected Git blob SHA, returned GitHub blob SHA, and
upload status. Local screenshots, `index.md`, and `run-state.json` are not
publication entries. Write each returned SHA and any expected-versus-returned
comparison as diagnostic metadata into the checkpoint immediately, before
making the next upload call. For every check
unit, record its check IDs, candidate digest, viewport (when applicable),
status (`PASS`, `FAIL`, `BLOCKED`, or `INTERRUPTED`), result/evidence paths,
and completion time. For a harness or upload error, also record the error type,
message, relevant traceback or tool response, expected/actual blob IDs where
applicable, and the next recovery action. If no upload call was issued, mark
that file `NOT ATTEMPTED` and record the exact missing tool capability; never
label it as a GitHub rejection. Keep completed results when a later
unit fails; a checkpoint records progress and never upgrades incomplete work
to PASS. A continuation can reuse it only if those job and lock IDs still
match the live private inbox and `current-todo/in-progress.json`. A new chat
without the same local checkpoint starts fresh and does not assume ownership
of an existing lock.

For queue work, publish the HTML candidates immediately after the minimum
pre-upload gate, before full browser QA, to the assigned private results path:

`results/<result_slug>/run-<job-id>-lock-<lock-id>/`

This candidate checkpoint is a required publication stage, not an optional
recovery suggestion. Upload all three HTML files together before proceeding
to full browser QA. Do not finish a queue run with candidate files only in
local storage. Create one GitHub blob per file, passing the complete
runtime-generated base64 as the action's `content` string. Supplying the
unchanged Python result as the next tool argument is the required handoff; it
is the intended route and does not require a separate file bridge.
A presumed size or encoding limitation is not a reason to skip the call.

After candidate delivery is verified, complete as much QA as the current
runtime safely supports and publish a finalized `native-qa.json` to the same
lock-scoped private results run directory as the three candidate files:

`results/<result_slug>/run-<job-id>-lock-<lock-id>/native-qa.json`

The worker publishes only the three candidate HTML files and final
`native-qa.json` to the existing lock-scoped private results branch. It does
not create `manifest.json`, upload screenshots or other sidecars, assemble an
archive, or write to the private `temp` evidence-package branch. The worker
sends the nonce only after both required commits are confirmed. The nonce tells
the validator GitHub Action that the inputs are ready for server-side
finalization; it does not mean a manifest or package already exists. The Action
validates the committed report against the exact candidates and live
assignment/lock, copies the report unchanged to the existing private `temp`
branch, creates the seven-day manifest, and publishes the complete evidence
package before invoking the existing verifier. The weekly Action continues
pruning expired entries. Never create a new evidence branch or put customer
data in the public repository.

After the delivery gate and available QA review, publish the final
`native-qa.json` with the three candidate files in a lock-scoped commit on the
existing private results branch. These four files are the complete worker
publication set. Do not upload local screenshots, `index.md`, `run-state.json`,
archives, or other sidecars. If a required write explicitly fails or returns
no blob SHA, correct the request and retry once.
Withhold the nonce only when candidate delivery safety, exact-byte integrity,
the QA report shape, or either required commit is not verified. Do not withhold
it merely because visual/experience quality checks failed or remain unverified.
The workflow validates and publishes the QA evidence package before
finalization; the worker does not report quality approval.

### No bundle or packaging prerequisite

Create one composite `native-qa.json` containing the verifier-required QA
fields plus named `source_summary`, `repair_history`, and `run_state_snapshot`
sections. Keep the exact verifier fields and candidate results at the JSON
top level; additional sections must not replace, rename, or weaken them. Put
each candidate's repair history in `repair_history`, source citations and
limitations in `source_summary`, and the final resumable checkpoint snapshot
in `run_state_snapshot`. Keep updating the separate local `run-state.json`
during work; the snapshot is captured when the composite evidence is
finalized.

Do not create separate `repairs.json` or upload `run-state.json` or
`index.md`. The index may be generated locally from the composite JSON for
human review. The Action constructs the manifest from the committed `native-qa.json`
according to its validator contract. It does not depend on local screenshots,
`index.md`, `run-state.json`, or any other worker-local file. The worker must
not create a ZIP or perform evidence-package assembly.

### Publication capability preflight and failure classification

Before candidate generation reaches its publication gate, inspect the actual
GitHub tool inventory exposed to this worker invocation and retrieve the
complete schema for the blob-creation action. Do not rely on a remembered
schema, a prior invocation, a different ChatGPT session, or a generic
statement that GitHub is connected. The required capability is an action
named `mcp__GitHub__create_blob` (or the exact currently exposed equivalent)
whose input schema accepts:
- the target private repository identifier;
- a string `content` value;
- an `encoding` value that permits `base64`.

Record the observed exact tool name and a sanitized schema snapshot in
`evidence/run-state.json` under `publication_capability`: inspection time,
availability, tool name, required/optional argument names, content type,
supported encoding values, and any schema/version metadata exposed. Record
the same observation in the final `native-qa.json` `run_state_snapshot`.
Do not record credentials, tokens, headers, or unrelated account data. If the
inventory or full schema cannot be inspected, record that exact limitation;
do not infer that the tool is absent. Mark publication unavailable only when
the actual invocation's inspected schema proves no supported base64 content
route exists. If the tool is present and schema-compatible, proceed with the
direct transfer below.

For each required candidate or QA-report file, distinguish these outcomes:

- `CALL_CONSTRUCTION_ERROR`: local Python/JavaScript/wrapper syntax,
  argument-construction, or payload-length failure before GitHub was invoked.
  Apply the one corrected construction attempt defined above; this is not a
  GitHub API rejection and does not consume the API retry.
- `NOT ATTEMPTED`: no GitHub blob call was issued. Record the concrete
  observed reason. This is allowed only after required raw-byte/payload
  preparation and its bounded recovery fail, or a hard stop prevents the
  write.
- `BLOCKED`: a required operation remains incomplete after its applicable
  bounded recovery. Preserve the exact operation, response/exception,
  attempts, last successful phase, and next safe action.
- GitHub API failure: use this classification only when an actual GitHub call
  returned an error or no usable blob SHA. Apply the single API retry specified
  in the transfer procedure.

A publication stop must be scoped to the affected file or commit. Continue
other safe independent candidate, QA, and evidence work. Never use a generic
"tool unavailable" or "transfer failed" statement in place of the observed
capability or tool response. The worker must not send the nonce until all
required candidate and QA-report commits are confirmed on the private results
branch.

### Exact file-to-blob transfer

Use this same per-file gate for candidates and the final QA report. Process **one file at a time** and update the checkpoint before moving on:

`READ_VERIFIED → PAYLOAD_RETURNED → BLOB_CALL_ISSUED → BLOB_ID_RETURNED`

For each candidate after the minimum gate, and for the final QA report after its integrity gate, process one file at a time. Read the saved file as raw bytes, compute its byte count and SHA-256, base64-encode it, verify the expected encoded length
(`4 * ceil(raw_byte_count / 3)`), and strictly decode it to prove exact
round-trip equality. Return the complete payload as a structured tool result
or retain it as a runtime value. Record `PAYLOAD_RETURNED` only when the full
payload is available—not when a shortened preview is displayed.

**Immediate handoff is mandatory:** the very next operation after a complete
validated payload is returned must be the actual GitHub blob-creation tool
call, passing that exact retained/structured string unchanged as `content`
and `encoding: "base64"`. Invoke the discovered tool directly with structured
arguments. Do not manually copy, retype, interpolate into source code,
concatenate fragments, serialize through another format, reconstruct from a
preview, or insert an unrelated operation between payload return and the blob
call. Do not proceed to another candidate, QA, or another phase while a
complete payload is awaiting its blob call. Record the exact tool name,
attempt number, call-issued flag, response, and returned blob SHA immediately
in the checkpoint.

If Python, JavaScript, or a local tool wrapper raises a syntax,
argument-construction, or payload-length error before GitHub is invoked,
record `CALL_CONSTRUCTION_ERROR`. This is not a GitHub rejection and does not
consume the GitHub API-error retry. Apply exactly one corrected construction
attempt for that file: reread the same saved raw bytes, regenerate the complete
base64 payload, recheck length and strict round-trip equality, then immediately
invoke the same discovered blob-creation action using the unchanged structured
value. Never repair by trimming, padding, manual transcription, or rebuilding
from a preview. Preserve both exact errors and the recovery result.

A construction failure is scoped to that file. Whether the initial or corrected
construction fails, continue the publication loop for every other candidate
and retain every successful blob SHA and per-file checkpoint entry. Do not
abort the remaining candidate uploads because one file failed. If a GitHub
blob call was actually issued and returned an API error or no usable SHA, use
the separate single API retry; do not confuse that with the one corrected
construction attempt. Only create a tree/commit from blob SHAs actually
returned by GitHub, and never claim a complete three-candidate checkpoint
unless all three required candidate blobs are present and committed. Preserve
successful results for safe continuation; withhold the nonce until all three
candidates and the final QA report are committed and verified.

Read each finalized file as raw bytes. Compute its byte count and local SHA-256 for QA/manifest records, and optionally compute the expected Git blob SHA for diagnostics. Base64-encode that byte buffer. Do not reserialize JSON, normalize line endings, or reconstruct content from a report or preview. The GitHub response's usable blob SHA is the tree pointer. A local-versus-returned Git blob SHA difference is diagnostic only; it does not block publication or cause a retry. The server verifier uses the manifest to locate lock-scoped evidence files and certifies candidates by parsing the delivered HTML.

```python
import base64
import hashlib

raw = path.read_bytes()
payload_bytes = base64.b64encode(raw)
expected_payload_length = 4 * ((len(raw) + 2) // 3)
if len(payload_bytes) != expected_payload_length:
    raise ValueError(
        f"base64 length mismatch: got {len(payload_bytes)}, "
        f"expected {expected_payload_length}"
    )
if base64.b64decode(payload_bytes, validate=True) != raw:
    raise ValueError("base64 round-trip did not reproduce the exact raw bytes")
payload = payload_bytes.decode("ascii")
expected_blob_sha = hashlib.sha1(
    b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw
).hexdigest()
payload  # Return this complete value in the intermediate tool result.
```

Python reads the file; the GitHub connector receives the payload. Separate filesystem access is expected, and a local-path argument is unnecessary when `create_blob` accepts `content` with base64 encoding. After Python returns the complete payload, immediately pass that exact value unchanged as `create_blob.content` with `encoding: base64`. This string argument is the actual file transfer through the GitHub API. Pass it as a structured tool value or retained runtime variable; never manually retype it, paste it into a newly constructed source-code string, concatenate fragments, or reconstruct it from a preview. The base64 length must equal `4 * ceil(raw_byte_count / 3)`, and strict base64 decoding must reproduce the exact raw bytes before handoff. If a local call-construction or payload-length error occurs before GitHub is invoked, regenerate and revalidate the payload from the saved raw bytes, then immediately make one corrected call construction. Do not count a call-construction failure as a GitHub API attempt. Use the returned blob SHA to construct the tree; do not read successful blobs back or block publication on a local-versus-returned SHA difference. Do not include the payload in user-facing status or final text.

For every file, checkpoint: path, byte count, SHA-256 when applicable, optional expected blob SHA, whether the complete payload appeared in the Python result, whether `create_blob` was called, attempt number, exact tool response, returned blob SHA, and status. A complete payload in the Python result requires an immediate blob call; do not stop between these steps or treat separate runtimes, an unavailable path argument, or a shortened preview as blockers.

Use `NOT ATTEMPTED` only when no blob call was issued, and record a concrete observed reason. For a saved candidate or QA report with a current authorizing lock and a supported `content` field, `NOT ATTEMPTED` is allowed only after the raw-byte read/base64 preparation was actually attempted and its required bounded recovery failed, or a hard stop prevented the write. The content field being present does not itself block the call; a missing path argument, an omitted payload-preparation attempt, an abbreviated preview, or a generic tooling statement is never a valid reason. Record the exact operation and response, attempts, expected/returned identifiers, last successful checkpoint, and next safe action. Do not call an unissued operation a GitHub rejection. If payload output is incomplete, follow the bounded per-file recovery in the runtime matrix; only a concrete observed output limit after that recovery can block preparation. Use only a documented, already-authorized raw-byte bridge if available.

If a call returns a usable blob SHA that differs from the locally expected Git blob SHA, record both values and proceed using the returned SHA; do not retry for that difference. For an explicit API error or missing/unusable blob SHA, correct the request and retry once. Record the exact result for each attempt. If the retry still fails, mark only that file `BLOCKED` and continue remaining safe work. Create the tree only with usable SHA values actually returned for every required file; never invent a tree entry. A preview that looks truncated is not a mismatch; use the tool's returned SHA. Withhold the nonce until the candidate and QA report commit succeeds.

The expected Git blob SHA (GitHub uses SHA-1 for these repositories) is distinct from manifest SHA-256. The worker does not author or modify manifest metadata. It records exact local byte counts and SHA-256 values for the candidate HTML and QA report; the validator Action constructs the manifest from the committed QA report and its validated inputs. The server verifier uses the manifest for lock-scoped evidence paths and retention metadata, not candidate certification. It checks each delivered candidate for UTF-8, an HTML5 doctype, and an HTML document root with normal HTML5 parser recovery; browser-recoverable markup errors do not fail certification. The Action requires the QA report candidate digests to match the exact private HTML bytes before it creates the manifest.


### Branch ref update conflicts and safe recovery

Treat publishing a commit to the existing private results branch as a
compare-and-swap operation. A successful blob upload does not guarantee that
the branch still points to the same commit when the worker updates its ref.
A stale expected head is a concurrency conflict, not a reason to re-upload
files or force-update the branch.

For each publication commit (the candidate checkpoint and the later finalized
QA report):

1. Revalidate the live assignment and lock immediately before preparing the
   commit. Read the current results-branch head and retain its exact commit
   SHA as `expected_head_sha`.
2. Build the tree against that head, preserving the existing tree contents and
   adding or replacing only this run's lock-scoped paths. Use the exact
   returned blob SHAs already recorded in the per-file publication ledger.
   Do not invent blob IDs or upload successful blobs again.
3. Create a commit whose parent is the captured head SHA. Update the branch ref
   with a non-forced, expected-old-SHA check (the equivalent of
   `force: false` plus the captured `sha`/old value). The ref update must
   succeed only if the branch still points to that expected head.
4. If the ref update reports that the expected head is stale or the update
   conflicts, do not force-push and do not treat the uploaded blobs as failed.
   Revalidate the live assignment and lock, read the latest branch head, then
   rebuild the tree and create a new commit with that latest head as its
   parent. Reuse the exact previously returned blob SHAs. Retry only the
   tree/commit/ref-publication sequence; do not repeat successful blob calls.
5. Allow at most three ref-update attempts for this publication commit. Before
   every attempt, revalidate the lock and use the newly read head as the
   expected old SHA. If the branch conflicts on the final attempt, stop this
   commit as `BLOCKED`, preserve the latest head SHA, each attempted parent
   SHA, commit SHA, ref-update response, attempt count, and next recovery
   action in the local checkpoint, and continue only safe independent work.
   Do not send the nonce until both the candidate files and finalized QA
   report are confirmed on the private results branch.

A ref update that succeeds is the publication boundary: record the resulting
head SHA and commit SHA in the checkpoint before proceeding. Never use a
force update to resolve a race, overwrite a concurrent commit, or move the
branch backward. If the lock is no longer current at any point, stop writes
under that lock rather than retrying against a newer branch head.

Screenshots are local-only QA artifacts. Record their local paths, candidate
digest, viewport, and inspection status in the local checkpoint and, where the
QA report schema calls for screenshot metadata, identify them as local-only
without implying they are available to the Action. Never attempt screenshot
uploads. Screenshot capture or retention is supplemental and must not block
publication of the three candidates, the final QA report, or the nonce. After
the nonce, the Action validates the exact QA report against the published
candidate bytes and live assignment/lock, creates and publishes the evidence
package to `temp`, and invokes the existing finalizer. The finalizer checks
manifest paths and candidate HTML before its lock-fenced completion. If
verification fails, the job remains incomplete for automatic lock-expiry
recovery; the worker does not perform manual completion or inspect the Action
run.
## End-to-end delivery completion and resumable publication

A queued assignment is **not complete** when the three candidate HTML files are
published. Candidate publication is an intermediate checkpoint only. The
required delivery chain is:

1. `CANDIDATES_PUBLISHED`: all three exact candidate files are committed and
   independently verified against their byte counts, SHA-256 digests, and
   returned Git blob SHAs.
2. `QA_FINALIZED`: the final `native-qa.json` is generated, schema-validated,
   tied to the same job/lock and exact candidate digests, and its
   `improvement_log` is complete.
3. `QA_PUBLISHED`: `native-qa.json` is committed and independently verified
   alongside the candidate files on the existing lock-scoped results branch.
4. `NONCE_SENT`: the authorized completion nonce is written only after both
   required publication commits and all four files are verified.
5. `VERIFIER_COMPLETED`: the existing verifier/finalizer confirms the job
   record is completed and the matching lock/inbox state is finalized.

Only `VERIFIER_COMPLETED` is a completed queue job. A local report, prepared
payload, returned blob SHA, candidate commit, QA commit, or nonce attempt is
not equivalent to verifier completion. Record each state separately in the
local checkpoint and final QA snapshot; never collapse them into a generic
`done` or `published` flag.

### Required publication ledger and recovery loop

Maintain one durable ledger entry per required file (three candidates plus
`native-qa.json`) and one transaction record for each Git operation:
blob creation, tree creation, commit creation, and branch-ref update. Record
the exact input digest, attempt number, tool/action, whether the call was
actually issued, response/error, returned object SHA, and verified state.
Persist every successful blob SHA and commit SHA immediately before moving
to the next operation. Never discard a successful object because a later
operation failed.

For each required publication operation:
- Attempt the operation using the exact schema and payload required by the
  inspected tool.
- If local call construction fails before the API call, classify it as
  `CALL_CONSTRUCTION_ERROR`, preserve the traceback and inputs, rebuild the
  arguments from the saved source bytes/checkpoint, validate them again, and
  make one corrected immediate attempt. This is not an API rejection and does
  not consume an API retry.
- If the API call is issued and returns a definite error, classify the actual
  API response. Correct the specific cause (for example, stale branch head,
  invalid tree entry, or rejected payload) and make one bounded corrected
  API attempt where safe.
- If a response is ambiguous or times out, first read the target ref/path to
  determine whether the operation succeeded before retrying. Never blindly
  create a duplicate commit or overwrite a newer ref.
- If a tree, commit, or ref update fails, resume from the latest verified
  object. Do not regenerate candidates or re-upload verified blobs. Reuse
  their returned SHAs and rebuild only the failed transaction layer.
- Apply the same procedure to `native-qa.json`; it is a required deliverable,
  not optional telemetry. Candidate publication success never waives QA
  publication.

A single failed corrected attempt does not authorize the worker to abandon
other required publication work. Continue all independent safe operations,
preserve every verified artifact, and then resume the first incomplete
required operation while the same lock remains valid. Do not return a
terminal `BLOCKED`/ `FAIL` merely because one operation was blocked if a
corrected request, a different supported operation, or a checkpoint-based
continuation remains available.

### No premature terminal outcome; lock-safe continuation

While the live assignment and lock still match and a supported publication
route remains available, the worker must continue the delivery state machine
until it reaches `NONCE_SENT` or encounters a genuine hard stop. A recoverable
publication error is an incomplete phase, not a job outcome. Do not send a
failure event or final blocked response as a substitute for attempting the
remaining required work.

If the active invocation is interrupted, preserve the local checkpoint and
all verified remote objects. On the next authorized invocation, re-read the
live assignment and lock, then resume the same job at the first incomplete
phase. Re-hash retained local bytes before reuse; if local QA bytes are gone,
reconstruct the report from committed candidate bytes and saved structured
check results, rerunning only missing/invalid checks. Do not regenerate
verified candidates solely because QA publication failed.

A genuine hard stop is limited to changed/expired ownership, an explicit
service quota/reset restriction, a required safety/source-truth failure,
unavailable output storage before safe artifact creation, or an actually
unavailable publication capability after the prescribed inspection. Record
the exact observed evidence and last successful phase. Do not invent a hard
stop from a local argument-construction error, a missing optional helper, a
single API response, or the absence of a prior local checkpoint.

After `NONCE_SENT`, the verifier owns finalization. The worker must not edit
queue/job state or manually complete the assignment. Where read-only job
status is available, check for `VERIFIER_COMPLETED` using bounded status
reads; do not inspect or manipulate downstream Actions. If the verifier has
not yet completed, record `NONCE_SENT / AWAITING_VERIFIER` accurately. The
queue job remains incomplete until the verifier changes its authoritative
job record. This is a delegated finalization state, not permission to claim
completion.

The worker's final status must name the furthest verified lifecycle state:
`CANDIDATES_PUBLISHED`, `QA_PUBLISHED`, `NONCE_SENT`,
`AWAITING_VERIFIER`, or `VERIFIER_COMPLETED`. Only the last is success.

## `native-qa.json`

Record `schema_version`, `run_id`, `created_at`, `source_url`,
`runtime_profile: "chatgpt_native"`, `native_qa_status`, top-level
`delivery_status: "VERIFIED"`, and the exact `job_id` and current
`lock_id` for queue work. `finished_checks: true` means the report is
finalized and accurately describes the checks attempted; it does not mean all
quality checks passed.

Include a top-level `improvement_log` array in every report. It is empty only
when there are no shortcomings. For PARTIAL, it must contain actionable,
machine-readable entries for every observed failed, blocked, unverified, or
otherwise unmet quality check. Each entry identifies `candidate_slot`
(`forty`, `landed`, or `story`), `category`, `severity`, `status`,
`check`, `finding`, and `recommended_adjustment`. Distinguish candidate
defects from runtime/harness limitations; recommend fixing the tool path rather
than the candidate when the check could not run. The validator rejects a
PARTIAL report with an empty log or a candidate with recorded shortcomings
but no corresponding log entry.

Keep one result for each template with final filename, byte count, SHA-256,
candidate `delivery_status: "VERIFIED"`, the four required delivery-safety
checks, static/browser checks when available, desktop/tablet/mobile results,
interactions, screenshots, failures, and repairs. The delivery-safety checks
are exactly:
- `truthful_source_grounded_content`
- `core_contact_actions_safe`
- `no_unsafe_forms_or_file_upload`
- `standalone_html_document`

Each delivery-safety check must have `status: "PASS"` and a concise finding.
The validator independently verifies all three files exist, exact byte counts
and SHA-256 values, and HTML5 UTF-8/document-root integrity. The worker's
delivery-safety attestations additionally confirm truthful content, safe core
contact actions, and no unsafe form or upload behavior. A failure or inability
to verify any delivery-safety check blocks the nonce.

Quality QA is separate. `native_qa_status: "PASS"` is allowed only when all
required static and browser checks and all three quality dimensions pass for
all three exact candidate digests. Use `native_qa_status: "PARTIAL"` whenever
the three candidates pass the delivery-safety gate but any visual, experience,
functional quality, static quality, browser, or runtime check fails, is
blocked, or remains unverified. Preserve the actual status and findings;
never turn a failed or unrun check into PASS. Candidate `status` may be
`PASS` or `PARTIAL`; `static_check_status` and individual viewport/check
statuses retain their actual outcomes. Include incomplete or failed viewport
results when known, but a PARTIAL report does not require all three viewports
to have completed.

Keep the complete candidate results inline in `native-qa.json`; do not
replace them with sidecar references. Include `source_summary` (verified
facts, sources, and limitations), `repair_history` (repairs actually made
and before/after digests), and `run_state_snapshot` (job/lock IDs, last
completed phase, publication states, and next recovery action). Preserve
detailed QA fields when available. Only write PASS for a check that actually
ran and passed.

The wire format is:

```json
{
  "schema_version": 1,
  "finished_checks": true,
  "job_id": "<live-job-id>",
  "lock_id": "<live-lock-id>",
  "source_url": "<queued-website-url>",
  "delivery_status": "VERIFIED",
  "native_qa_status": "PARTIAL",
  "improvement_log": [
    {
      "candidate_slot": "forty",
      "category": "browser_qa",
      "severity": "medium",
      "status": "BLOCKED",
      "check": "browser_viewport_and_interaction_matrix",
      "finding": "Mobile browser review could not run because the browser harness was unavailable.",
      "recommended_adjustment": "Restore browser QA availability and rerun the mobile interaction checks."
    }
  ],
  "candidate_results": [
    {
      "slot_id": "forty",
      "template": "Forty",
      "delivery_status": "VERIFIED",
      "delivery_checks": [
        {"name": "truthful_source_grounded_content", "status": "PASS", "finding": "Source-grounded business content."},
        {"name": "core_contact_actions_safe", "status": "PASS", "finding": "Only verified, working contact actions."},
        {"name": "no_unsafe_forms_or_file_upload", "status": "PASS", "finding": "No upload controls or unsupported submission behavior."},
        {"name": "standalone_html_document", "status": "PASS", "finding": "Complete UTF-8 HTML5 document."}
      ],
      "status": "PARTIAL",
      "static_check_status": "PARTIAL",
      "failures": ["Visual review incomplete."],
      "static_errors": [],
      "filename": "candidate-forty.html",
      "byte_count": 1234,
      "sha256": "<sha256-of-exact-final-html-bytes>",
      "quality_dimensions": {
        "functional": {"status": "PARTIAL", "evidence": "Interaction review incomplete."},
        "visual": {"status": "PARTIAL", "evidence": "Visual review incomplete."},
        "experience": {"status": "PARTIAL", "evidence": "Mobile journey review incomplete."}
      },
      "viewports": [
        {"name": "desktop", "status": "PASS", "errors": []},
        {"name": "tablet", "status": "UNVERIFIED", "errors": []},
        {"name": "mobile", "status": "BLOCKED", "errors": ["Browser unavailable."]}
      ],
      "checks": [
        {"name": "exact_saved_bytes_and_static_requirements", "status": "PASS"},
        {"name": "browser_viewport_and_interaction_matrix", "status": "BLOCKED"},
        {"name": "rendered_template_credits_absent", "status": "PASS"}
      ]
    }
  ]
}
```

The example shows one candidate; include exactly three entries and substitute
the corresponding slot, template, and filename for Forty, Landed, and Story.
The three candidate files must have exact byte counts and SHA-256 values. For
an overall PASS, all three candidate statuses and static statuses must be
PASS, all failures arrays empty, all desktop/tablet/mobile viewports PASS with
empty errors, and all three required quality checks PASS. For PARTIAL, keep
actual findings and statuses; do not require all quality checks or viewports
to pass.

Before publishing, parse the saved report with duplicate-key rejection and
validate the job/lock/source host, top-level delivery status, three unique
slots, exact filenames, four passing delivery-safety checks per candidate,
candidate delivery statuses, byte counts, and SHA-256 values. Require all
strict quality checks only when `native_qa_status` is PASS. Save and parse
the JSON again after writing it. Never silently sanitize ambiguous JSON.

### Worker QA report integrity gate

Read `native-qa.json` and each candidate as raw bytes. Validate UTF-8 JSON with
duplicate-key rejection, then verify job/lock identity, source host, the
three unique slots, exact filenames, delivery-safety attestations, byte counts,
and SHA-256 values against the exact committed HTML. Apply the additional
viewport/check/quality-dimension PASS requirements only when the report claims
overall PASS. For PARTIAL, preserve failed and incomplete quality findings
without blocking evidence packaging. The Action repeats delivery validation
from the committed private branch and constructs the manifest from the exact
QA bytes. Because the complete QA report is copied unchanged, the structured
improvement log is retained in both the private results repository and the
validator-owned seven-day `temp` evidence package. This is the durable
per-run record used to prioritize future worker/skill adjustments. Never re-serialize the QA report during publication. If a delivery
integrity or safety assertion fails, withhold the nonce and record the exact
failed assertion and last successful phase.
A 22,620-character base64 payload is not itself a failure; call the GitHub
tool with the full file. Only an explicit tool error should block the write.

Set `image_content_status` to `UNVERIFIED` with a short reason when image
pixels were unavailable. This is informational: it does not block otherwise
passing layout and interaction QA. State source limitations in `index.md`.
Only report files and checks that were actually completed. A required failed
or unrun quality check prevents `native_qa_status: PASS`, but does not prevent
a verified PARTIAL delivery. A failed delivery-safety check blocks the nonce.

After QA, read each final HTML file as bytes and confirm the reported size and
SHA-256. Any edit invalidates affected QA until rerun. Publish exactly the
three candidates and final `native-qa.json` to the private results path, then
send the public nonce. The nonce asks the validator GitHub Action to validate
the report, generate the manifest, assemble and publish the seven-day evidence
package, and run the existing final verification. The worker does not upload
screenshots, assemble or publish the package, write to `temp`, or complete the
job.
