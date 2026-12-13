# ChatGPT-native candidates and evidence

This contract describes the files the active ChatGPT worker can produce and
verify. Do not require repository validators, official-suite parity, external
image review, or an unrelated toolchain.

## Output files

Save these standalone documents at the output root:

- `candidate-forty.html`
- `candidate-landed.html`
- `candidate-story.html`
- `evidence/native-qa.json` as the single published evidence document
- `evidence/index.md` as a local-only readable companion, generated from the JSON when useful
- Candidate-specific viewport and contact screenshots when the runtime and publication route support them. Capture and inspect screenshots for QA when supported; if the GitHub tool cannot accept their exact local bytes, keep them in the local deliverable and mark them `local_only` in `native-qa.json` and `index.md`.
- `evidence/run-state.json` as a mutable local-only checkpoint; never include it as a separate manifest entry or upload it.

The checkpoint records the current `job_id`, `lock_id`, local output path,
last completed phase, `publication_capability` and the inspected tool/schema
or authorized bridge, `recovery_mode`, `candidate_generation_status`,
`first_candidate_saved`, and any `stop_code`. It also records each candidate's
path/byte count/SHA-256, publication status, and QA status at candidate-and-
viewport granularity. Keep a publication
ledger with one entry per required file: repository path, local byte count and
SHA-256 when applicable, optional expected Git blob SHA, returned GitHub blob
SHA, and upload status. Write each returned SHA and any expected-versus-returned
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

After full QA, publish evidence to the existing private `temp` branch under:

`evidence/<job-id>/lock-<lock-id>/`

The manifest lists every required verifier evidence file except itself, using
repository-root-relative paths. Each entry includes exact byte count and
SHA-256. Screenshots are optional supplemental files and must never be listed
in the manifest. Include the job ID and lock ID, `created_at_utc`, and an
`expires_at_utc` exactly seven days later. The weekly public Action prunes
expired entries from the existing `temp` branch. Never create a new evidence
branch or put customer data in the public repository.

After QA passes, publish the composite `native-qa.json` and its separate
`manifest.json`; these are the only required evidence blobs. Do not finish
with required evidence only in local storage, or with only the HTML checkpoint
published. Use one GitHub blob call for `native-qa.json` and one for the
manifest, then create the complete tree and commit on the existing `temp`
branch. If a write explicitly fails or returns no blob SHA, correct the
request and retry once. On a persistent actual GitHub error, preserve
successful writes and exact error details, resume the missing stage under a
valid lock, and withhold the nonce until both private ref updates succeed.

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
human review. The manifest lists exactly the required published evidence
payload, `evidence/<job-id>/lock-<lock-id>/native-qa.json`; it excludes itself
and all local-only files and screenshots. The manifest remains a separate
required upload because it cannot list its own digest. A ZIP or other
packaging step is unnecessary and must never gate these two uploads.

### Exact file-to-blob transfer

Use this same per-file gate for candidates and required evidence. Process **one file at a time** and update the checkpoint before moving on:

`READ_VERIFIED → PAYLOAD_RETURNED → BLOB_CALL_ISSUED → BLOB_ID_RETURNED`

For each candidate after the minimum gate, and for each required evidence file after its integrity gate, actively attempt the raw-byte read and payload preparation whenever the current lock authorizes writes and the GitHub schema supports base64 `content`. Do not wait for a payload to appear or classify an untried preparation step as blocked. If the read/encoding operation errors or produces incomplete output, follow the bounded runtime recovery and record the exact per-file outcome. As soon as a complete payload is returned, the next operation must be the actual GitHub `create_blob` call with that unchanged string as `content` and `encoding: base64`.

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

Use `NOT ATTEMPTED` only when no blob call was issued, and record a concrete observed reason. For a saved candidate with a current authorizing lock and a supported `content` field, `NOT ATTEMPTED` is allowed only after the raw-byte read/base64 preparation was actually attempted and its required bounded recovery failed, or a hard stop prevented the write. The content field being present does not itself block the call; a missing path argument, an omitted payload-preparation attempt, an abbreviated preview, or a generic tooling statement is never a valid reason. Record the exact operation and response, attempts, expected/returned identifiers, last successful checkpoint, and next safe action. Do not call an unissued operation a GitHub rejection. If payload output is incomplete, follow the bounded per-file recovery in the runtime matrix; only a concrete observed output limit after that recovery can block preparation. Use only a documented, already-authorized raw-byte bridge if available.

If a call returns a usable blob SHA that differs from the locally expected Git blob SHA, record both values and proceed using the returned SHA; do not retry for that difference. For an explicit API error or missing/unusable blob SHA, correct the request and retry once. Record the exact result for each attempt. If the retry still fails, mark only that file `BLOCKED` and continue remaining safe work. Create the tree only with usable SHA values actually returned for every required file; never invent a tree entry. A preview that looks truncated is not a mismatch; use the tool's returned SHA. Withhold the nonce until both private ref updates succeed.

The expected Git blob SHA (GitHub uses SHA-1 for these repositories) is distinct from manifest SHA-256. Keep manifest metadata accurate for local evidence files; do not modify it to match an unexpected remote blob. The server verifier uses the manifest for lock-scoped evidence paths and retention metadata, not candidate certification. It checks each delivered candidate for UTF-8, an HTML5 doctype, and an HTML document root with normal HTML5 parser recovery; browser-recoverable markup errors do not fail certification. It does not require uploaded evidence payload digests or candidate QA digests to match locally computed values.

Screenshot retention is best-effort:

attempt at most one upload per screenshot, passing runtime-generated base64
directly as the tool argument without manually transcribing or reconstructing
it. Add successful screenshot blobs under
`evidence/<job-id>/lock-<lock-id>/optional-screenshots/`, but never list them
in the manifest. If an upload cannot be made or fails, keep the screenshot
local, mark it `local_only` in `native-qa.json`, disclose it in `index.md`,
and continue without retrying. Screenshot upload status must not block the
required evidence commit or nonce; the verifier does not require screenshot
files and ignores unlisted screenshot copies. Publish candidates first,
finish QA and the manifest, publish required evidence, then send the public
nonce after both private ref-update calls succeed. The verifier checks that
the lock-scoped manifest and listed evidence paths exist, then checks each
delivered candidate for UTF-8, an HTML5 doctype, and an HTML document root
using normal HTML5 parser recovery. It does not require a complete QA report
or digest matches for evidence payloads or candidate files. If
verification fails, it leaves the job incomplete for automatic
lock-expiry recovery; the worker does not perform duplicate readback or
inspect the Action run.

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

Before publishing evidence or sending the nonce, perform a local shape gate on
the saved `native-qa.json`: require `finished_checks` to be boolean `true`;
require the exact job, lock, and source host; require the three unique
lowercase `slot_id` values; require `status` and `static_check_status` to be
`PASS`, both failure arrays to be empty, and `filename`, `byte_count`, and
`sha256` to match each final HTML file; require a `viewports` list with exactly
the three named passing entries and empty `errors`; and require a `checks` list
containing the three exact passing check names above. Save and parse the JSON
again after writing it. If any shape or value is wrong, correct the report
from actual saved QA results before publication. Do not send the nonce until
the verifier-shaped report, required evidence, and candidates have all been
published successfully.

### Pre-publication evidence integrity gate

Before creating any GitHub blob for `native-qa.json` or `manifest.json`, validate the finalized local files and fail closed:

1. Read `native-qa.json` as raw bytes, decode as UTF-8, and parse the exact saved bytes as JSON. Require the verifier shape gate above, the exact job and lock IDs, three unique candidate slots, and candidate byte counts and SHA-256 digests matching the frozen HTML files. Reject trailing non-whitespace data, malformed JSON, duplicate object keys, invalid required structures, or any candidate digest mismatch. Use a parser configured to reject duplicate object keys rather than silently keeping the last value. If a JSON Schema for this queue wire format is available, validate against it too; absence of an optional schema does not replace the required shape checks.
2. Read `manifest.json` as raw bytes, parse the exact saved bytes, and require the exact job and lock IDs, the seven-day expiry, and exactly one `files` entry for `evidence/<job-id>/lock-<lock-id>/native-qa.json`. Its `byte_count` and SHA-256 must equal the raw bytes of the finalized `native-qa.json`. The manifest must not list itself, `index.md`, `run-state.json`, or screenshots.
3. Recompute and record byte counts and SHA-256 values from the final raw bytes of both files. Only after both files pass, base64-encode those same byte buffers for the GitHub blob calls. Do not reserialize, normalize newlines, or reconstruct either payload after validation.
4. Do not silently sanitize or auto-repair JSON in the validator. The validator must report a precise error and block publication. If the worker identifies a narrow, deterministic repair, repair the authoritative local source explicitly, record before/after hashes, regenerate the manifest from the corrected QA bytes, and rerun the entire integrity gate before uploading. Do not guess at or mechanically rewrite ambiguous content.

A failure in this gate blocks evidence publication and the nonce; preserve candidates and other completed work. Record the file, failed assertion, observed values, and last successful phase in the run checkpoint. The gate validates the exact payload that will be uploaded, not a preview or a separately reconstructed copy.

A 22,620-character base64 payload is not itself a failure; call the GitHub
tool with the full file. Only an explicit tool error should block the write.

Set `image_content_status` to `UNVERIFIED` with a short reason when image
pixels were unavailable. This is informational: it does not block otherwise
passing layout and interaction QA. State source limitations in `index.md`.
Only report files and checks that were actually completed. A required failed
or unrun check prevents `native_qa_status: PASS`.

After QA, read each final HTML file as bytes and confirm the reported size and
SHA-256. Any edit invalidates affected QA until rerun. The worker sends the
public nonce only after all three candidates and the full seven-day evidence
package are published successfully. The public verifier then checks the
current lock, manifest paths and valid candidate HTML before
completing the job and removing the lock and assignment.
