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
UTF-8 text as the action's `content` string with `encoding: "utf-8"`. Supplying
the unchanged decoded string as the next tool argument is the required handoff; it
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
statement that GitHub is connected. The required capabilities are:
- a blob-creation action named `mcp__GitHub__create_blob` (or the exact
  currently exposed equivalent) whose schema accepts the target private
  repository, string `content`, and `encoding: "utf-8"`;
- a blob-read action named `mcp__GitHub__fetch_blob` (or the exact currently
  exposed equivalent) whose schema accepts the repository and returned blob
  SHA and returns UTF-8 text for exact read-back verification.

Record the observed exact tool name and a sanitized schema snapshot in
`evidence/run-state.json` under `publication_capability`: inspection time,
availability, tool name, required/optional argument names, content type,
supported encoding values, and any schema/version metadata exposed. Record
the same observation in the final `native-qa.json` `run_state_snapshot`.
Do not record credentials, tokens, headers, or unrelated account data. If the
inventory or full schema cannot be inspected, record that exact limitation;
do not infer that the tool is absent. Mark publication unavailable only when
the actual invocation's inspected schema proves no supported UTF-8 content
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

### One shared text-file upload path

All four worker publication files use **one identical upload implementation**:
- `candidate-forty.html`
- `candidate-landed.html`
- `candidate-story.html`
- `native-qa.json`

The three HTML candidate uploads are the proven reference implementation.
Publish `native-qa.json` by repeating that same method, not by creating a
JSON-specific uploader or serialization path. The only per-file inputs that
change are the source path, destination path, retained content string, and
per-file checkpoint metadata. The GitHub action, argument names, encoding,
read-back procedure, and tree/commit handling remain identical.

Do not branch on file extension or MIME type. Do not route JSON through
`update_file`, the GitHub Contents API, a separate wrapper, a JSON-specific
blob helper, or a different encoding. Do not parse and re-serialize the
finalized report for upload. Validate the JSON before publication, save the
final file once, then upload the exact saved bytes just as an HTML file is
uploaded. The report's JSON structure is not a reason to change the transport.

The only permitted blob-call shape for every file is the same direct
`mcp__GitHub__create_blob` action invocation with:
- `repository_full_name`: the assigned private repository;
- `content`: the complete retained UTF-8 string read from that file;
- `encoding`: `"utf-8"`;
- `link_id`: the already-authorized GitHub account connection.

Use the exact same argument keys and call path for HTML and JSON. Do not
introduce a separate JSON payload object, template, interpolation step,
concatenation, preview copy, or manual reconstruction. If a JSON call cannot
be constructed, compare its invocation construction to the last successful
HTML invocation and change only the file-specific content/path/checkpoint
values. Do not redesign the transport or add another upload layer.

**The Python-to-tool handoff must preserve one complete content value.** Keep
the full decoded string as a single runtime value and pass that value directly
to the `content` argument of the GitHub blob action. Do not print the file
for later copying, use a truncated tool-output preview, summarize it, rebuild
JSON from parsed fields, or manually reproduce any section. For
`native-qa.json`, this explicitly prohibits reconstructing
`candidate_results` or omitting fields such as Story QA details. The source
file on disk—not a displayed excerpt or a separately assembled object—is the
sole content authority.

If the available runtime cannot pass the complete Python-produced string to
the GitHub action unchanged, do not issue a shortened or reconstructed call.
Record `PAYLOAD_HANDOFF_UNAVAILABLE`, preserve the original file and
checkpoint, and resume only when an exact handoff path is available. This is
not a GitHub API rejection.

Before calling GitHub, calculate and retain the expected Git blob SHA from
the original bytes. After `create_blob` returns, compare its SHA with that
expected value. A mismatch is a `PAYLOAD_HANDOFF_MISMATCH`: do not add the
blob to a tree or commit. Read it back only to diagnose the mismatch, then
reload the original saved bytes and make the one corrected attempt. The
corrected attempt must again use the complete unchanged string; never patch
the uploaded content manually. A blob is eligible for publication only when
the returned SHA matches the expected Git blob SHA and read-back proves exact
byte equality.

### Exact UTF-8 file-to-blob transfer

Process **one file at a time** through the same shared routine and update the
checkpoint before moving on:

`READ_VERIFIED → UTF8_TEXT_READY → BLOB_CALL_ISSUED → BLOB_ID_RETURNED → BLOB_READBACK_VERIFIED`

GitHub's `create_blob` action accepts `encoding: "utf-8"`. All four
publication files are text (standalone HTML or JSON), so UTF-8 is the
authoritative transfer format. **Do not base64-encode these files.** Do not
compare character count with byte count or add a file-type-specific length
check.

For each candidate and the final QA report, using the same shared routine:

1. Read the finalized saved file as raw bytes. Compute `byte_count` and
   SHA-256 from those original bytes.
2. Decode the bytes with strict UTF-8 (`errors="strict"`). Invalid UTF-8
   is a real source-file integrity failure; never replace invalid bytes or
   normalize Unicode.
3. Retain the complete decoded string as one runtime value. Verify
   `content.encode("utf-8") == raw_bytes`. This exact equality proves the
   text argument round-trips to the original bytes.
4. Record `character_count = len(content)` and
   `byte_count = len(raw_bytes)` as separate diagnostics. They may differ
   for non-ASCII text. Never compare them as if interchangeable and never
   derive byte count from string length.
5. Immediately invoke the same direct `mcp__GitHub__create_blob` action
   using the exact retained string unchanged as `content`, with
   `encoding: "utf-8"` and the same repository/account arguments used for
   candidate HTML. Do not insert an unrelated operation between preparation
   and the blob call.
6. Persist the returned blob SHA immediately. Then call the same
   `mcp__GitHub__fetch_blob` action with that SHA. Verify the returned text
   re-encodes to the exact original bytes, and verify its byte count and
   SHA-256. Do not proceed to tree creation until read-back passes.

The expected Git blob SHA may be calculated from the original bytes for
diagnostics using Git's standard `sha1(b"blob " + decimal_length + NUL +
raw_bytes)` construction. The returned GitHub SHA is authoritative as the
tree pointer. A mismatch between locally calculated and returned Git blob
SHA must be investigated; do not silently ignore it. The read-back content
must still match the exact original bytes.

A small standard-library preparation helper is available in
`chatgpt_worker/scripts/publish_temp_evidence.py`:
`prepare_utf8_blob_payload(path)`. Use this same helper for each of the
four files when it is available in the worker runtime; it returns the
complete UTF-8 string and metadata calculated from raw bytes
(`byte_count`, `character_count`, `sha256`,
`expected_git_blob_sha`, and `encoding`). The helper only prepares and
validates the text; the worker must still make the same immediate direct
GitHub blob call for every file. Do not invoke a different helper for JSON.

If Python, JavaScript, or a local wrapper raises a syntax,
argument-construction, or payload-length error before GitHub is invoked,
record `CALL_CONSTRUCTION_ERROR`. Capture the exact exception, character
count, UTF-8 byte count, expected file byte count, and SHA-256. This is not a
GitHub API rejection and does not consume the API retry. Apply one corrected
construction attempt by rereading the same saved bytes, strictly decoding,
proving round-trip equality, retaining the complete string, and immediately
calling the same blob action with the same argument shape. Do not trim, pad,
normalize, replace characters, or fall back to base64.

If the actual blob call returns an error or no usable SHA, classify the
observed API result separately and apply the single bounded API retry only
after correcting the observed cause. For an ambiguous timeout/response,
inspect the expected object/path before retrying; do not blindly create
duplicates. A construction failure is scoped to that file. Preserve
successful blob SHAs and continue other independent safe file operations.

For every file, checkpoint: source path, original byte count, character
count, SHA-256, optional expected Git blob SHA, encoding, whether the
complete UTF-8 string was retained, whether `create_blob` was actually
called, attempt number, exact tool response, returned blob SHA, read-back
result, and status. A complete retained string requires an immediate blob
call. Use `NOT ATTEMPTED` only when no blob call was issued, with the
concrete observed reason. Never call an unissued operation a GitHub rejection.

Only create a tree from blob SHAs actually returned by GitHub and verified by
read-back for every required file. Preserve each successful object and
resume from it if a later tree, commit, or ref operation fails. Never
regenerate or re-upload a verified candidate because QA-report publication
failed. Do not send the nonce until all three candidate files and final
`native-qa.json` are committed and verified.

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
The worker transfers the exact decoded UTF-8 text. Never use character count as a substitute for byte count; non-ASCII QA findings and improvement-log text are expected.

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
