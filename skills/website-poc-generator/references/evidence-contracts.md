# ChatGPT-native candidates and evidence

This contract defines the worker's local QA artifacts and its only two queue-publication deliverables: the three candidate HTML files and final `native-qa.json`. The validator GitHub Action owns validation of those commits, manifest creation, evidence-package assembly/publication, and handoff to the existing verifier. The worker never assembles or publishes the final evidence package. Do not require external image review or an unrelated toolchain.

## Output files

Save these standalone documents at the output root:

- `candidate-forty.html`
- `candidate-landed.html`
- `candidate-story.html`
- `native-qa.json` is generated and committed only by the GitHub Actions QA finalizer; it is not a worker-local publication deliverable.
- `evidence/index.md`, `evidence/run-state.json`, candidate-specific screenshots, and other local QA artifacts remain local-only. Never upload screenshots or local checkpoints.

The local checkpoint records job/lock IDs, local output path, last completed
phase, candidate byte counts/SHA-256, candidate publication SHAs, advisory QA
results, the inspected candidate-publication capability, the QA-finalizer
workflow identity/run, and the exact last successful phase. It is not a
publication input and is never uploaded.

### Candidate checkpoint publication

For queue work, publish all three candidate HTML files together after the
minimum delivery-safety gate, before full advisory browser QA, to the assigned
private results path:

`results/<result_slug>/run-<job-id>-lock-<lock-id>/`

The three candidate HTML files are the worker's only publication deliverable.
Use the actual inspected, authorized GitHub candidate-publication interface.
For each candidate, calculate byte count and SHA-256 from original saved
bytes, decode strict UTF-8 where text transfer is required, and verify exact
read-back bytes and the returned Git blob SHA before including it in the
candidate checkpoint tree/commit. Preserve the successful blob IDs and
checkpoint commit.

The worker must not publish `native-qa.json`, a report payload, screenshots,
`index.md`, `run-state.json`, archives, or other sidecars. It must not
create a separate QA-report uploader or route report content through
`create_blob`, `create_file`, the Contents API, transcript copying, or a
Python-to-connector handoff.

### GitHub Actions QA finalizer (required prerequisite)

A dedicated, enabled GitHub Actions workflow must exist before a production
lock is acquired. The existing post-nonce validator is not this workflow:
the validator runs after nonce and cannot produce the report required before
nonce. The QA finalizer is triggered automatically by the candidate
checkpoint commit (or another explicitly implemented and documented
repository-native trigger); do not assume a workflow-dispatch API exists.

The finalizer runs with authorized access to the private results repository
and authoritative queue/lock records. It must reject a missing, expired,
superseded, or mismatched assignment/lock. It resolves the lock-scoped path
from the live queue state and candidate checkpoint, never from a guessed
worker-supplied path.

The finalizer retrieves the three committed candidate blobs directly from
GitHub and independently verifies:
- exact Git blob SHA for each candidate;
- raw byte count and SHA-256;
- strict UTF-8 decoding and exact standalone HTML document structure;
- the candidate checkpoint commit and exact lock-scoped file paths.

It then runs the authoritative HTML parser/static checks and browser QA
against those exact retrieved bytes. Required viewports are 1440×900,
768×900, and 390×844. Run applicable functional/contact interactions,
visual checks, and experience/usability checks. QA evidence must identify
the exact candidate SHA-256 and viewport. Do not reconstruct, normalize, or
rewrite candidate HTML before testing.

The Action generates `native-qa.json` itself from the exact candidate bytes,
live job/lock metadata, and checks it actually executed. It includes exactly
three candidate results, delivery-safety checks, quality dimensions,
viewport/interaction outcomes, source summary/limitations, repair history
where applicable, and a structured `improvement_log`. Every failed, blocked,
unverified, or unmet quality finding must have an actionable entry. Distinguish
candidate defects from Action/harness limitations. The log may be empty only
when no shortcomings remain.

The Action computes report byte count, SHA-256, and expected Git blob SHA
inside its runner from the final report bytes. It commits `native-qa.json`
into the same lock-scoped directory as the three candidate files, without
changing their blobs. Before committing and immediately before final
verification, it revalidates the live lock. If ownership changes or expires,
it must not write under the old lock. A new lock requires a new
lock-scoped directory and a new report whose `lock_id` matches that lock;
the three unchanged candidate Git blobs may be referenced again without
regeneration.

After commit, the Action reads back the report and all three candidates and
independently verifies report bytes, report Git blob SHA, report SHA-256,
candidate byte counts/SHA-256/blob IDs, JSON schema, job/lock identity,
candidate references, and improvement-log completeness. It exposes a
machine-readable success/failure result and the report commit/blob IDs to
the worker. A workflow run marked successful without these checks is not
sufficient.

The worker waits for the finalizer associated with its candidate checkpoint
commit. It may use supported read-only Actions/run and repository reads to
confirm the exact finalizer run, report path, report commit, report blob SHA,
and successful read-back. It must not send the nonce until QA publication is
verified. The existing post-nonce validator then validates the committed
report, creates the manifest, publishes the seven-day evidence package, and
invokes the existing verifier. It remains responsible for evidence packaging,
not QA report generation.

The worker may run local ChatGPT-native QA to guide safe repairs. These
results and screenshots are advisory/local-only; the final report is based
on the authoritative Action run. If the Action finds a defect, it reports the
finding; it does not silently edit candidate files. Any repair must be made
under the valid worker lock, published as a new candidate checkpoint, and
retested by a new finalizer run.

### Candidate publication failure classification

For candidate publication, distinguish:
- `CALL_CONSTRUCTION_ERROR`: a local argument or wrapper error before the
  GitHub API call. Record the actual exception and apply only the bounded
  correction in the candidate transfer procedure.
- `NOT ATTEMPTED`: no candidate blob call was issued; record the concrete
  missing capability or hard stop.
- `BLOCKED`: candidate publication remains incomplete after bounded
  recovery.
- GitHub API failure: use only when an actual GitHub call returned an error
  or no usable blob SHA.

Do not apply these worker-side upload classifications to `native-qa.json`.
The Action owns report creation and publication. A finalizer failure is
classified by its actual workflow/run/check result, not as a Python-to-GitHub
payload-handoff error.

### Candidate blob integrity

For each candidate, calculate byte count and SHA-256 from original saved
bytes. When the current candidate-publication tool uses UTF-8 text, decode
strictly and prove `content.encode("utf-8") == raw_bytes`. Keep character
count and byte count as separate diagnostics. Compare the returned Git blob
SHA with the locally expected Git blob SHA and read back the blob; require
exact byte equality before tree creation. Preserve verified blobs and resume
from the last successful Git object if tree, commit, or ref update fails.

Branch-ref updates use non-forced compare-and-swap semantics against the
captured branch head. On conflict, reread the branch head and live lock,
rebuild only the tree/commit layer, and never force-update or blindly
re-upload verified blobs.

## End-to-end delivery completion and resumable publication

The required delivery chain is:

1. `CANDIDATES_PUBLISHED`: all three exact candidate files are committed
   under the current lock-scoped path and independently verified.
2. `QA_FINALIZER_RUNNING`: the automatic GitHub Actions finalizer is running
   against that exact candidate checkpoint and live lock.
3. `QA_PUBLISHED`: the finalizer generated, committed, and read-back verified
   `native-qa.json` beside the candidates.
4. `NONCE_SENT`: the worker sends the authorized nonce only after confirming
   the finalizer's successful report publication.
5. `VERIFIER_COMPLETED`: the existing verifier confirms the authoritative
   job record is complete and finalizes the matching lock/inbox state.

Only `VERIFIER_COMPLETED` is a completed queue job. A local QA report,
candidate commit, finalizer start, workflow success without report verification,
or nonce attempt is not equivalent to completion.

### Recovery and ownership

Maintain a candidate publication ledger and a finalizer run record. Preserve
candidate blob SHAs, candidate commit SHA, finalizer workflow/run ID, report
commit SHA, report blob SHA, and all read-back verification results. Never
discard a successful candidate object because finalization failed.

If the finalizer fails, inspect its actual run/check result and preserve the
candidate checkpoint. Do not try to publish the report from Python or through
a second GitHub API. Correct the Action/workflow defect or wait for the next
authorized invocation. Re-run finalization only against the same exact
candidate checkpoint and current valid lock; do not regenerate candidates
unless they were repaired.

If the lock expires before the Action commits the report, the Action must
stop before writing. The next authorized worker reclaims the same assigned
job through the lock protocol, creates the new lock-scoped directory, and
references the already-verified candidate blobs unchanged. The finalizer then
creates a new report with the new lock identity and recomputes all report
digests. Never write the old report under the new lock without regenerating
its lock metadata, and never write into the old lock-scoped path after fencing.

After `NONCE_SENT`, the verifier owns finalization. The worker does not edit
queue/job state or manually complete the assignment. Use bounded read-only
job-record checks to distinguish `AWAITING_VERIFIER` from
`VERIFIER_COMPLETED`. The final response states the furthest verified phase.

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

### GitHub Actions QA report integrity gate

The QA finalizer is the sole author and publisher of `native-qa.json`.
It generates the report in the same runner that reads and verifies the exact
candidate blobs. The worker must not upload or reconstruct the report.

The finalizer's report must include `schema_version`, `run_id`,
`created_at`, `source_url`, `runtime_profile: "github_actions"`,
`native_qa_status`, top-level `delivery_status: "VERIFIED"`, and exact
`job_id` and current `lock_id`. `finished_checks: true` means the Action
completed all checks it could execute and accurately records any blocked or
unverified checks; it does not mean every quality check passed.

Include exactly three candidate results with final filename, raw byte count,
SHA-256, Git blob SHA, candidate delivery status, four required delivery
safety checks, static/parser checks, browser checks, desktop/tablet/mobile
results, interactions, failures, and repairs. Delivery-safety checks are:
- `truthful_source_grounded_content`
- `core_contact_actions_safe`
- `no_unsafe_forms_or_file_upload`
- `standalone_html_document`

The Action must independently check the committed HTML for the first,
second, third, and fourth items. A delivery-safety failure or inability to
verify one of them prevents nonce authorization. Quality is separate:
PASS requires all required checks and quality dimensions to pass for all
three exact candidate digests. PARTIAL is appropriate when delivery safety
passes but one or more quality checks fail, are blocked, or remain unverified.
FAIL is for an executed delivery-safety failure; BLOCKED is for invalid
ownership, unavailable required source/input, or inability to verify exact
candidate/report bytes.

Include a top-level `improvement_log` array. For every failed, blocked,
unverified, or unmet quality check, include an actionable entry with
`candidate_slot`, `category`, `severity`, `status`, `check`,
`finding`, and `recommended_adjustment`. Distinguish candidate defects
from Action/harness limitations. A PARTIAL report with shortcomings cannot
have an empty log. Preserve source URLs, facts, and source limitations in
`source_summary`; include actual repairs in `repair_history`; include
candidate checkpoint, job/lock identity, finalizer run, report commit, and
verification metadata in `run_state_snapshot`.

The finalizer computes the report's byte count and SHA-256 from its final
serialized bytes, writes the file into the existing lock-scoped results
directory, commits it, then reads it back. It verifies exact byte equality,
byte count, SHA-256, Git blob SHA, duplicate-key-free JSON, job/lock identity,
three candidate references, and improvement-log completeness. It also
re-reads all three candidate blobs and verifies their original IDs, byte
counts, and SHA-256 values have not changed.

The worker confirms the exact finalizer run and successful report
read-back using read-only repository/Actions results. It does not recompute
or upload the report. The existing post-nonce validator independently
validates the committed report and creates the manifest/evidence package;
the finalizer's successful result is a prerequisite, not a replacement for
that validator or the existing verifier.

