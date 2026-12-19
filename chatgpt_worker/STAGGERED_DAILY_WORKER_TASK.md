# Staggered ChatGPT worker task

This file is the scheduled-worker entrypoint, not a second operating manual.
The public dispatcher publishes the next eligible customer to the private
`current-todo/assignment.json` inbox. Workers process only that assignment;
they never search the full queue or choose a customer.

## Recurring schedule is immutable

The recurring Website POC worker task must remain enabled and unchanged after
every outcome—success, partial success, failure, blocked/preflight failure,
connector/API error, claim conflict, timeout, or no eligible assignment.
Workers must never pause, disable, stop, cancel, delete, skip, snooze, or
reschedule it; edit its recurrence or next-run time; or call an automation
control to change, suspend, or restore it. A successful or failed invocation
ends only that attempt. Preserve the next scheduled run so it can retry or
process the next assignment normally. This rule is unconditional and is not
overridden by any worker error or job result. A worker may stop only its
current invocation for a documented safety condition; it may not stop the
recurring task.

## Every run

1. **Refresh and verify the complete public instruction set first.** Before
   reading the private assignment, lock, or any production state—and before
   creating a run directory, researching, generating, or writing—resolve the
   current `hometownredesignsites/git-content` branch head for
   `chatgpt-worker` exactly once. Fetch every file below from that same
   resolved commit, not from a moving branch between requests:
   - `chatgpt_worker/STAGGERED_DAILY_WORKER_TASK.md` (this entrypoint)
   - `chatgpt_worker/GENERATION_WORKER_CONTRACT.md`
   - `skills/website-poc-generator/SKILL.md` (canonical installed skill)
   - `skills/website-poc-generator/references/evidence-contracts.md`
   - `skills/website-poc-generator/references/chatgpt-runtime-capability-matrix.md`
   - `skills/website-poc-generator/references/worker-lock-protocol.md`
   - `skills/website-poc-generator/references/recovery-procedures.md`
   - `skills/website-poc-generator/references/source-research.md`

   Verify the resolved commit and each fetched file's exact repository path
   and blob SHA against that commit's complete Git tree. If the connector
   exposes the commit SHA, record it; otherwise record the resolved branch
   head and each verified blob SHA, plus the precise metadata limitation.
   Do not normalize file contents during integrity verification.

   Treat this freshly fetched, single-commit instruction set as authoritative
   for the entire invocation. Re-read the fetched entrypoint, contract, skill,
   and applicable references; do not continue from cached/installed skill
   text, a prior invocation's local copy, or saved task instructions when
   they differ. If any required path is absent from the complete tree, any
   returned content fails its blob-SHA check, or any required file cannot be
   retrieved through the supported authenticated GitHub read routes, stop
   before reading or modifying private production state and report the exact
   path, pinned commit, expected/actual SHA, and retrieval errors. A single
   route failure is not proof of absence or permission failure; try the
   supported authenticated connector routes against the same pinned commit.
   Never silently fall back to stale instructions.

   This is an automatic per-invocation refresh, not a one-time setup. Every
   scheduled or manually invoked worker repeats it, so the next run
   automatically receives the latest skill and validator-repair rules. No
   per-worker prompt, account message, or manual reminder is required.

   **Retrieve private queue documentation resiliently before reading the
   assignment or lock.** Use only
   `hometownredesignsites/git-content-private`, branch
   `chatgpt-worker`. First resolve that branch's current head SHA, then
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
      `https://api.github.com/repos/hometownredesignsites/git-content-private/contents/<URL-encoded-path>?ref=<resolved-head-sha>`
   2. Raw content:
      `https://raw.githubusercontent.com/hometownredesignsites/git-content-private/<head-sha>/<path>`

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

2. Read the live private assignment. If it is missing or not `assigned`,
   report `no assignment` and stop.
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
5. Process the assigned job through the complete authorized lifecycle in the
   generation worker contract: preflight, lock-safe generation and QA,
   candidate-and-QA publication, committed-file read-back, optional best-effort Files
   staging cleanup, final ownership revalidation, and one nonce handoff. Do not stop after candidates are generated or committed
   while a required safe phase remains. Pause only for a genuine hard blocker
   (such as lost ownership, an unsafe candidate, unavailable required storage,
   or an unresolvable publication-integrity failure). A synthetic pre-lock
   publication test is not required; test writes using actual deliverables after
   ownership is valid. Files cleanup errors are never hard blockers. Preserve verified work and
   report the exact blocker and resumable phase. Never select another job,
   alter queue completion state, clear another worker's lock, or perform
   downstream verification, promotion, deployment, or content-post handoff.

## Authority and change control

The worker contract defines the document hierarchy and non-negotiable
orchestration boundaries. The generator skill owns candidate design and QA
requirements. The lock, evidence, recovery, and runtime references own their
respective detailed procedures. In case of overlap, follow the specialized
reference for that operation; do not create a second procedure in this
entrypoint. When changing a lease, publication, retry, digest, or recovery
rule, update its authoritative reference first and keep this file as a pointer.
