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

After full QA, publish the finalized `native-qa.json` to the same lock-scoped
private results run directory as the three candidate files:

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

After QA passes, publish the final `native-qa.json` with the three candidate
files in a lock-scoped commit on the existing private results branch. These
four files are the complete worker publication set. Do not upload local
screenshots, `index.md`, `run-state.json`, archives, or other sidecars. If a
required write explicitly fails or returns no blob SHA, correct the request and
retry once.
Withhold the nonce until the candidate and QA report commit succeeds. The
workflow validates and publishes the QA evidence package before finalization;
the worker does not report the job complete.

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

### Publication capability and failure classification

Use `PUBLICATION_TOOL_UNAVAILABLE` only after inspecting the current GitHub
tool inventory and schema and confirming that neither a supported
`create_blob` action with a base64 `content` field nor an already-authorized
file-backed bridge can accept the exact saved bytes. The mere absence of a
local-path argument, a separate Python/GitHub runtime, a shortened tool
preview, or an untried payload-preparation step is not evidence that
publication is unavailable.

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

For each candidate after the minimum gate, and for the final QA report after its integrity gate, actively attempt the raw-byte read and payload preparation whenever the current lock authorizes writes and the GitHub schema supports base64 `content`. Do not wait for a payload to appear or classify an untried preparation step as blocked. If the read/encoding operation errors or produces incomplete output, follow the bounded runtime recovery and record the exact per-file outcome. As soon as a complete payload is returned, the next operation must be the actual GitHub `create_blob` call with that unchanged string as `content` and `encoding: base64`.

If Python, JavaScript, or a local tool wrapper raises a syntax, argument-construction, or payload-length error before GitHub is invoked, record `CALL_CONSTRUCTION_ERROR`; this is not a GitHub rejection and does not consume the API-error retry. A length mismatch must be checked against `4 * ceil(raw_byte_count / 3)` and corrected by regenerating from the saved bytes, not by trimming or padding the payload. Pass the corrected complete string through a structured value or retained variable—never by manual transcription. Immediately invoke the actual `create_blob` operation. If the payload is no longer available, regenerate it from the exact saved raw bytes, verify its expected length and round-trip equality, and make the call immediately after it is returned. Allow one corrected construction attempt per file. If construction still fails, preserve both exact errors, mark only that file blocked, and continue every remaining candidate/evidence upload and safe QA work. Do not stop the run solely because the first tool-call expression was malformed.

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
## `native-qa.json`

Record `schema_version`, `run_id`, `created_at`, `source_url`,
`runtime_profile: "chatgpt_native"`, `native_qa_status`, and the exact
`job_id` and current `lock_id` for queue work. Include one result for each
template with final filename, byte count, SHA-256, static checks, browser and
version when available, desktop/tablet/mobile results, interactions,
screenshots, failures, and repairs. Record Python, Playwright, Chromium,
rendering, byte-integrity, and screenshot capabilities actually used.

Keep the required verifier fields at the top level and include these additional
sections in the same JSON: `source_summary` (verified facts, sources, and
limitations), `repair_history` (all candidate repairs and their before/after
digests), and `run_state_snapshot` (job/lock IDs, last completed phase,
publication states, and next recovery action). These sections consolidate
information that used to be split across files. They do not change the
verifier's required top-level QA shape.

Keep the complete candidate results required by the verifier inline in
`native-qa.json`; do not replace them with sidecar references. It must include
`finished_checks: true`, `job_id`, `lock_id`, a source URL matching the queued
website, and `native_qa_status: "PASS"`. `candidate_results` must contain
Forty, Landed, and Story exactly once. Match the verifier's wire format below;
semantically equivalent fields such as `final_filename`, separate
`desktop`/`tablet`/`mobile` objects, or `required_check_ids` do not satisfy it.
The public finalizer reads the named fields and rejects a report that uses a
different shape.

```json
{
  "schema_version": 1,
  "finished_checks": true,
  "job_id": "<live-job-id>",
  "lock_id": "<live-lock-id>",
  "source_url": "<queued-website-url>",
  "native_qa_status": "PASS",
  "candidate_results": [
    {
      "slot_id": "forty",
      "template": "Forty",
      "status": "PASS",
      "static_check_status": "PASS",
      "failures": [],
      "static_errors": [],
      "filename": "candidate-forty.html",
      "byte_count": 0,
      "sha256": "<sha256-of-exact-final-html-bytes>",
      "viewports": [
        {"name": "desktop", "status": "PASS", "errors": []},
        {"name": "tablet", "status": "PASS", "errors": []},
        {"name": "mobile", "status": "PASS", "errors": []}
      ],
      "checks": [
        {"name": "exact_saved_bytes_and_static_requirements", "status": "PASS"},
        {"name": "browser_viewport_and_interaction_matrix", "status": "PASS"},
        {"name": "rendered_template_credits_absent", "status": "PASS"}
      ]
    }
  ]
}
```

The example shows one candidate; include exactly three entries and substitute
the corresponding values for `forty`, `landed`, and `story`, with their exact
final filenames. `byte_count` and `sha256` must describe the frozen HTML bytes
that were QA-tested and uploaded. Preserve the detailed QA fields (browser,
interactions, screenshots, repairs, and per-check evidence) alongside these
required fields; do not replace the required fields with a summary or sidecar
reference. Only write `PASS` for a check that actually ran and passed.

Before publishing the QA report or sending the nonce, perform a local shape gate
on the saved `native-qa.json`: require `finished_checks` to be boolean `true`;
require the exact job, lock, and source host; require the three unique lowercase
`slot_id` values; require `status` and `static_check_status` to be `PASS`, both
failure arrays to be empty, and `filename`, `byte_count`, and `sha256` to match
each final HTML file; require exactly the three named passing viewports with
empty `errors`; and require the three exact passing check names above. Reject
malformed JSON, duplicate object keys, trailing non-whitespace data, invalid
required structures, or candidate digest mismatches. Save and parse the JSON
again after writing it. If a value is wrong, correct the report from actual
saved QA results and rerun the full gate. Do not silently sanitize or repair
ambiguous JSON in the Action; it must report the exact failed assertion.

### Worker QA report integrity gate

Read `native-qa.json` and each candidate as raw bytes. Validate UTF-8 JSON with
duplicate-key rejection, then verify the job/lock identity, source host,
required candidate slots, filenames, statuses, viewport results, check names,
byte counts, and SHA-256 values against the exact saved HTML. The worker
publishes only the QA report with the candidates; it does not create or upload
a manifest. The Action repeats the QA/candidate checks from the committed
private branch and constructs the manifest from the exact QA bytes. Never
re-serialize the QA report during publication. If any integrity check fails,
withhold the nonce and record the file, failed assertion, observed values, and
last successful phase in the run checkpoint.
A 22,620-character base64 payload is not itself a failure; call the GitHub
tool with the full file. Only an explicit tool error should block the write.

Set `image_content_status` to `UNVERIFIED` with a short reason when image
pixels were unavailable. This is informational: it does not block otherwise
passing layout and interaction QA. State source limitations in `index.md`.
Only report files and checks that were actually completed. A required failed
or unrun check prevents `native_qa_status: PASS`.

After QA, read each final HTML file as bytes and confirm the reported size and
SHA-256. Any edit invalidates affected QA until rerun. Publish exactly the
three candidates and final `native-qa.json` to the private results path, then
send the public nonce. The nonce asks the validator GitHub Action to validate
the report, generate the manifest, assemble and publish the seven-day evidence
package, and run the existing final verification. The worker does not upload
screenshots, assemble or publish the package, write to `temp`, or complete the
job.
