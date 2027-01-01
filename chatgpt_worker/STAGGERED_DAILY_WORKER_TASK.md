# Staggered ChatGPT worker task

This file is the scheduled-worker entrypoint, not a second operating manual.
The public dispatcher publishes the next eligible customer to the private
`current-todo/assignment.json` inbox. Workers process only that assignment;
they never search the full queue or choose a customer.

## Schedule and recovery authority

The recurring Website POC worker schedule must remain enabled and unchanged
after every outcome. Workers must never pause, disable, stop, cancel, delete,
skip, snooze, reschedule, or edit its recurrence or next-run time.

The canonical execution, recovery, hard-stop, and quality policy lives in
[the Website POC generator skill](../skills/website-poc-generator/SKILL.md),
under **Recovery-first execution policy**. The skill's specialized references own the detailed operation procedures. Follow that policy for every failure: recover through the
operation's authoritative procedure, preserve verified work, and continue
every safe required phase. A blocker ends only the current invocation; it
never suppresses a future scheduled run.

This entrypoint owns invocation refresh, integrity verification, assignment
discovery, and routing to the specialized procedures below. It must not
duplicate their retry or hard-stop rules.

## Bootstrap journal fallback in the persistent ChatGPT Library

The normal Phase 1 lifecycle log remains authoritative and must still be committed/read back in `hometownredesign/git-content-private:chatgpt-worker` before any assignment or lock inspection. The persistent ChatGPT Library is a **bootstrap-only fallback**, not a replacement lifecycle log and not a production repository.

Before the first GitHub documentation request, determine whether this worker runtime exposes the native ChatGPT Files/Library operations needed to create a UTF-8 file, upload it to the Library, and read it back. Verify Library authentication/availability with a bounded read-only capability check. Do not infer availability from the fact that ChatGPT itself is running. If supported, create a unique per-invocation folder and an initial bootstrap journal event before attempting GitHub communication; this is a standby record that makes a subsequent GitHub startup failure durably recordable. Use a path of the form `/Hometown Redesign/Worker Bootstrap Journal/phase1/<YYYY-MM-DD-UTC>/<invocation_id>/`. Generate a UUID for `invocation_id` before the first GitHub request when the runtime permits; otherwise record it as `null` and use a collision-resistant timestamp plus runtime-generated unique file name.

Use immutable, uniquely named JSON event files (for example, `0001-bootstrap-started.json`, `0002-public-doc-fetch-failed.json`) rather than concurrent in-place appends. Create each file through the supported native runtime file mechanism, upload it using the ChatGPT Files Library operation, then list/read it back and compare exact UTF-8 content. Do not overwrite an existing event. The Library is account-level persistent storage, not an isolated worker filesystem; unique per-invocation folders and immutable event names prevent workers from overwriting each other's records.

Each bootstrap event must contain: `schema_version`, `invocation_id` (nullable), `worker_id` (nullable until generated), UTC timestamp, sequence number, startup stage, operation, repository, documentation path (nullable), API route, actual sanitized failure response/exception (or explicit `NOT_ATTEMPTED`), last successfully verified repository/commit/tree/path/blob SHA, `normal_lifecycle_log_initialized`, and concise disposition. Preserve actual HTTP status/body summary or connector error code/message; distinguish no response, timeout, permission denial, missing path in a verified tree, and integrity mismatch. Never include tokens, authorization headers, secrets, Base64, full private payloads, or unnecessary customer data.

If a GitHub bootstrap operation fails, write and verify a distinct failure event in the Library before trying another GitHub route whenever Library remains available. If a later GitHub route succeeds and the normal private lifecycle log is initialized, include the Library folder/event references in that log and write a final Library linkage event pointing to the exact private lifecycle-log path, commit SHA, and blob SHA. Do not delete the Library evidence after synchronization. The Library copy is supplemental bootstrap evidence; the private GitHub lifecycle log becomes authoritative once initialized.

The Library fallback is strictly read/write limited to its own bootstrap journal. It MUST NOT inspect or mutate assignments, claims, locks, candidates, inboxes, or production repository state. It grants no authority to bypass either documentation gate, GitHub authentication, API preflight, initial lifecycle-log commit/readback, or post-log documentation pinning. If the Library capability check, upload, or exact readback fails, record the failure in the available execution diagnostic channel; do not claim durable bootstrap logging. If both GitHub and Library logging are unavailable, stop before all production-state operations and report the precise unavailable routes. Never use Dropbox, another repository, an unverified local path, or an unauthenticated public route as an improvised substitute.


## Every run

1. **Refresh and verify the complete public instruction set first.** Before
   reading the private assignment, lock, or any production state—and before
   creating a run directory, researching, generating, or writing—resolve the
   current `hometownredesign/git-content` branch head for
   `chatgpt-worker` exactly once. Fetch every file below from that same
   resolved commit, not from a moving branch between requests:
   - `chatgpt_worker/STAGGERED_DAILY_WORKER_TASK.md` (this entrypoint)
   - `chatgpt_worker/GENERATION_WORKER_CONTRACT.md`
   - `skills/website-poc-generator/SKILL.md` (canonical installed skill)
   - `skills/website-poc-generator/references/evidence-contracts.md`
   - `skills/website-poc-generator/references/native-qa.schema.json`
   - `skills/website-poc-generator/references/chatgpt-runtime-capability-matrix.md`
   - `skills/website-poc-generator/references/worker-lock-protocol.md`
   - `skills/website-poc-generator/references/recovery-procedures.md`
   - `skills/website-poc-generator/references/source-research.md`
   - `skills/website-poc-generator/references/worker-execution-log.schema.json`

   **Use the authenticated GitHub REST API explicitly for public branch/tree
   integrity; file retrieval or commit search alone is not sufficient.** Use
   the GitHub connector's generic authenticated `fetch` operation for these
   API URLs (never Web Search, public web retrieval, or an unauthenticated
   browser):
   - Resolve the branch:
     `https://api.github.com/repos/hometownredesign/git-content/branches/chatgpt-worker`
     Read `commit.sha` and pin that exact SHA for the whole refresh.
   - Resolve the pinned commit's root tree before requesting the tree:
     `https://api.github.com/repos/hometownredesign/git-content/git/commits/<commit.sha>`
     Read `tree.sha` from the commit response as the expected root-tree SHA.
     The commit SHA and tree SHA are different Git object identifiers; never
     compare them to each other.
   - Retrieve the complete recursive tree using that root-tree SHA:
     `https://api.github.com/repos/hometownredesign/git-content/git/trees/<tree.sha>?recursive=1`
     Require HTTP success, response `sha` equal to the expected root-tree SHA
     from the commit metadata, and `truncated: false`. A partial tree is not
     complete. The tree response SHA must not be compared with the commit SHA.
   - Build an index from each tree entry's exact `path` and `sha`. Confirm
     all ten required paths below exist as blobs, then compare every fetched
     file's blob SHA with its corresponding tree entry.
   - Fetch every file pinned to that same commit SHA, never the moving branch.
     Prefer the authenticated repository file-fetch operation. If it fails
     or omits a verifiable blob SHA, use the authenticated generic `fetch`
     operation on the GitHub Contents API URL
     `https://api.github.com/repos/hometownredesign/git-content/contents/<URL-encoded-path>?ref=<commit.sha>`.
     Verify the returned `path` and `sha`; decode Base64 content to exact
     bytes before parsing. A raw-content fallback may be used only through
     the authenticated connector, pinned to the same commit, and its Git blob
     SHA must be calculated from exact bytes using
     `SHA1("blob " + decimal_byte_length + NUL + bytes)`.
   - Never normalize line endings, trim whitespace, reserialize JSON, or
     otherwise transform bytes before integrity verification.

   **Do not stop after a high-level connector operation fails.** A failed
   `fetch_file`, commit-search result, unsupported metadata field, or one
   failed URL is only a route failure. Continue with the explicit generic
   authenticated REST calls above. If the branch endpoint itself fails,
   try the authenticated Git reference endpoint
   `https://api.github.com/repos/hometownredesign/git-content/git/ref/heads/chatgpt-worker`
   and resolve its `object.sha` (dereference an annotated tag only when
   required by the returned object type). If the recursive tree request fails,
   retry that exact URL once; then report the actual endpoint error. Do not
   claim the connector lacks branch/tree capability until these generic
   authenticated API requests have actually been attempted.

   Treat this freshly fetched, single-commit instruction set as authoritative
   for the entire invocation. Re-read the fetched entrypoint, contract, skill,
   and applicable references; do not continue from cached/installed skill
   text, a prior invocation's local copy, or saved task instructions when
   they differ. If the branch cannot be resolved, a complete non-truncated
   tree cannot be retrieved, any required path is absent from that verified
   tree, or fetched bytes fail their expected blob-SHA check, stop before
   reading or modifying private production state and report the exact endpoint,
   path, pinned commit, expected/actual SHA, and error. Never silently fall
   back to stale instructions.

   This is an automatic per-invocation refresh, not a one-time setup. Every
   scheduled or manually invoked worker repeats it, so the next run
   automatically receives the latest skill and validator-repair rules. No
   per-worker prompt, account message, or manual reminder is required.

   **Retrieve private queue documentation resiliently before reading the
   assignment or lock.** Use only
   `hometownredesign/git-content-private`, branch
   `chatgpt-worker`. Never use the obsolete owner
   `hometownredesignsites`; it is not the production repository and must not
   be treated as an access target or a reason to request permission changes.
   The three schema files are only valid at the exact `schemas/` paths listed
   below; do not try root-level `job.schema.json`, `assignment.schema.json`,
   or `in-progress.schema.json` paths. A failed fetch at an incorrect owner
   or path is a configuration/path error, not evidence of missing access.
   First resolve that branch's current head SHA, then
   inspect its recursive Git tree (or equivalent branch-pinned directory
   listing) to establish the exact required paths and blob SHAs. The required
   files are:
   - `private_automation/queue/generation/README.md`
   - `private_automation/queue/generation/schemas/job.schema.json`
   - `private_automation/queue/generation/schemas/assignment.schema.json`
   - `private_automation/queue/generation/schemas/in-progress.schema.json`

   **Use the authenticated GitHub connector for every private-repository
   read.** The repository-file fetch operation is the first choice. If it
   fails, invoke the following fallbacks through the same authenticated
   connector's generic fetch operation (not Web Search, public web retrieval,
   or an unauthenticated browser):
   1. GitHub Contents API:
      `https://api.github.com/repos/hometownredesign/git-content-private/contents/<URL-encoded-path>?ref=<resolved-head-sha>`
   2. Raw content:
      `https://raw.githubusercontent.com/hometownredesign/git-content-private/<head-sha>/<path>`

   Pin every route to the exact same resolved private branch head. Do not use
   `web.run` or a public search/retrieval route for these private files. A 404
   from a web route, unsupported route, or one connector operation is only a
   failed retrieval attempt; it is not evidence of missing files or a
   permission problem. Continue through the remaining supported authenticated
   connector routes for that exact path. Do not guess alternate paths or
   silently switch branches.

   Confirm that each returned document is complete, readable, and matches the
   tree's expected blob SHA. For Contents API responses, inspect the returned
   path, SHA, encoding, and decoded content. For raw content, calculate the
   Git blob SHA-1 from the exact bytes (`SHA1("blob " + byte_length + NUL + bytes)`)
   and compare it with the tree entry. Do not normalize line endings or
   otherwise alter content during verification.

   Classify failures accurately:
   - **Route failure:** one supported retrieval method failed; continue.
   - **Missing documentation:** the exact required path is absent from the
     complete, verified tree at the resolved head.
   - **Authentication/access failure:** the authenticated connector cannot
     read the repository or branch/tree; a single file-route 404 is not enough.
   - **Integrity failure:** returned bytes do not match the expected blob SHA;
     stop before reading production state or writing.

   If the repository and tree are readable but a file route fails, report a
   retrieval-route failure, not a permissions failure.

   Read and understand all four required private documentation files
   before reading `assignment.json`, the live lock, or other production queue
   state. Record the private branch/head SHA, exact paths, expected blob SHAs,
   retrieval method that succeeded, and failed-attempt errors. If a required
   documentation file is absent from the verified tree, or every supported
   retrieval method fails or returns content that cannot be verified, stop
   without reading or modifying assignments, locks, queue records, or
   production data; report the exact path, branch/head, methods, and errors.
   Never substitute cached/stale documentation.

   **Canonical startup order — the only authoritative ordering for every worker invocation.**
   No assignment, job, lock, inbox, or other production queue state may be
   inspected, and no production write of any kind may occur, until the sequence
   below reaches its specified stage. In particular, the invocation log is
   not permission to write before both documentation integrity gates pass.

   1. **Resolve and verify public instructions.** Complete the public
      `git-content:chatgpt-worker` branch, commit, complete-tree, required-path,
      and exact-blob verification above. Read the complete pinned instruction
      set and references.
   2. **Resolve and verify private queue documentation.** Complete the private
      `git-content-private:chatgpt-worker` branch/tree/path/blob checks above and
      read all four required private documentation files. Do not inspect live
      queue state during this step.
   3. **Generate invocation and worker IDs.** Only after both documentation
      gates pass, generate distinct fresh UUIDs `invocation_id` and `worker_id`.
      Use `invocation_id` as the per-run log identity and `worker_id` as the
      lock-owner identity. Capture the UTC start time and actual worker display
      name (or `null` if unavailable). Do not derive either ID from assignment
      or lock state.
   4. **Commit and read back the initial invocation log.** Create
      `private_automation/queue/generation/worker-logs/<YYYY-MM-DD-UTC>/<invocation_id>.json`
      with `invocation_id`, `worker_id`, `repository`, `branch`, the complete
      pinned public/private documentation path-to-blob-SHA sets,
      `current_status: "STARTED"`, `current_stage: "documentation_verified"`,
      and the `INVOCATION_STARTED` event. Include the verified public/private
      head SHAs and documentation-gate evidence. Commit only this log path to the
      existing private branch using the documented tree-preserving,
      non-forced compare-and-swap procedure. Read it back and verify its exact
      content and blob SHA. Do not read the assignment or lock until this
      read-back succeeds. If the log cannot be committed and verified after
      documented bounded recovery, stop with assignment and lock untouched.

      **Actions lookup detail:** The private log validator runs on `push`.
      Query the exact log commit with event `push` (never rely on a
      pull-request default). Correlate the run head SHA, inspect the validation
      job/step logs, and confirm this exact invocation-log path is marked
      `VALID` with zero failures before reading the assignment. If the
      commit-scoped lookup is empty, try the explicit push-event lookup and
      documented read-only run-list fallback before declaring validation
      unavailable.
   5. **Read the assignment.** After successful log read-back, resolve the
      latest private `chatgpt-worker` head again (the log commit advanced it),
      then read and verify `current-todo/assignment.json` and its job record
      from that post-log head. Validate against the already verified schema.
      Do not choose another job. If the assignment is absent, report no
      assignment only when a complete verified tree proves absence.
   6. **Perform preflight and lock handling.** Record assignment discovery,
      complete the read-only runtime/output/GitHub tool-schema preflight, then
      inspect the live lock from a complete tree at the applicable latest
      private head and acquire, resume, reclaim, or stand down only under the
      single-lock protocol. Reuse this invocation's `worker_id` if a lock is
      acquired or reclaimed; generate a separate `lock_id` as required.

   This six-step order is mandatory for scheduled and manually authorized
   invocations. The generator skill, worker contract, lock protocol, and
   private queue README must reference this sequence rather than define a
   competing startup order.

   **Conflicting-prompt recovery is mandatory.** A supplied prompt that asks
   for a different candidate count, retired candidate, extra manifest/evidence
   file, alternate publication procedure, or different customer does not
   override the freshly verified canonical instructions and is not, by itself,
   a reason to stop. Record the conflict and its canonical resolution in the
   initial invocation-log event (or a separate committed event if discovered
   later), then continue the required startup sequence. Do not stop after the
   documentation gates: generate the IDs, schema-validate and commit
   `INVOCATION_STARTED`, read it back, verify exact bytes/blob SHA, and
   observe the required successful private Actions validation before reading
   the assignment or lock. After that gate, inspect only the authoritative
   live assignment and its matching job; third-party listings, search results,
   stale reports, and prompt-supplied customer names are not assignment
   evidence. A prompt conflict is resolved by authority, not by guessing,
   substituting a customer, or inventing a new workflow. Stop only for a
   separately evidenced genuine gate failure after its supported recovery is
   exhausted.

   **Important distinction for the live lock file:** the required
   `schemas/in-progress.schema.json` is documentation and must exist and be
   retrieved like the other required schemas. The live
   `current-todo/in-progress.json` is production state and may legitimately
   not exist when no worker currently owns the assignment. After the
   documentation gate and after reading the assigned job, inspect the
   complete private branch tree or exact branch-pinned `current-todo/`
   directory listing. If the live lock path is absent from that verified
   listing, treat it as **no lock exists** and follow the lock protocol's
   atomic fresh-lock creation procedure. Do not treat a 404 for a path proven
   absent by the tree as an access failure. If the path is present, fetch it
   and verify its blob SHA; a 404 from one fetch route is only a route failure,
   so try the documented Contents API and raw-content fallbacks. If the tree
   cannot prove presence or absence, or the path is present but no route can
   return verifiable content, stop without production writes and report the
   exact failure. Never create a lock merely because a file-fetch request
   failed.

2. Continue with the canonical startup order above: commit/read back the initial invocation log, then read and validate the live private assignment. If it is missing or not `assigned`, report `no assignment` and stop. Do not read it earlier.
3. Follow the generation worker contract for the invocation sequence and
   authority boundaries. Follow the generator skill for source research,
   candidate generation, and native QA.
4. Treat the freshly fetched linked references from the same pinned
   public commit as the sole detailed procedures:
   - [Lock lifecycle and fencing](../skills/website-poc-generator/references/worker-lock-protocol.md)
   - [Candidate/evidence publication, digests, nonce, and bounded
     post-nonce validator self-repair](../skills/website-poc-generator/references/evidence-contracts.md)
   - [Candidate repair and bounded regeneration](../skills/website-poc-generator/references/recovery-procedures.md)
   - [Runtime preflight and tool recovery](../skills/website-poc-generator/references/chatgpt-runtime-capability-matrix.md)
   - [Business/source research, contact/forms, image sourcing, and provenance](../skills/website-poc-generator/references/source-research.md)
5. Process the assigned job through the complete authorized lifecycle in the
   generation worker contract: preflight, lock-safe generation and QA,
   candidate-and-QA publication, committed-file read-back, optional best-effort Files
   staging cleanup, final ownership revalidation, and one nonce handoff. Do not stop after candidates are generated or committed
   while a required safe phase remains. Stop only the current invocation for a
   genuine hard blocker (such as lost ownership, unsafe candidate content,
   unavailable required storage after bounded recovery, or an unresolved
   publication-integrity failure after the applicable documented transfer
   routes and bounded recovery have been attempted). For remote checkpoint
   recovery (GitHub to Python), follow the authenticated per-file model-mediated
   Base64 relay and exact-byte verification in the runtime capability matrix
   and recovery-procedures.md. Do not confuse this with the Files Base64
   upload/read bridge, which is a local-to-GitHub publication fallback defined
   in evidence-contracts.md. A synthetic pre-lock publication test is not
   required; test writes using actual deliverables after ownership is valid. Files cleanup errors are never hard blockers. Preserve
   verified work and report the exact blocker and resumable phase. Never pause,
   disable, stop, cancel, or reschedule the recurring automation; stopping this
   invocation is not schedule control. Never select another job, alter queue completion state, clear another
   worker's lock, execute or replace the downstream validator/finalizer,
   perform promotion or deployment, or perform the content-post handoff.
   **Read-only observation of the exact matching Actions run and finalizer,
   plus read-only verification of the authoritative completed job/inbox state,
   is required by the evidence contract and is not downstream execution.**

## Authority and change control

The worker contract defines the document hierarchy and non-negotiable
orchestration boundaries. The generator skill owns candidate design and QA
requirements. The lock, evidence, recovery, and runtime references own their
respective detailed procedures. In case of overlap, follow the specialized
reference for that operation; do not create a second procedure in this
entrypoint. When changing a lease, publication, retry, digest, or recovery
rule, update its authoritative reference first and keep this file as a pointer.
