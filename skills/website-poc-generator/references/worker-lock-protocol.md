# Single in-progress lock

The exact startup order is defined only by
[the scheduled worker task entrypoint](../../../chatgpt_worker/STAGGERED_DAILY_WORKER_TASK.md).
This protocol is applicable only after both public and private documentation
integrity gates pass, the initial `INVOCATION_STARTED` log is committed and
read back, and the assignment has been read and validated. Do not interpret
lock procedures as permission to inspect the assignment or lock earlier.

This document is the sole authority for assignment ownership and the generation
lock lifecycle. It does not define candidate generation, publication, evidence,
or nonce mechanics; those belong to the [generator skill](../SKILL.md) and
[evidence contract](evidence-contracts.md).

## Queue and lock

The private queue has one inbox and one global lock:

- Inbox: `private_automation/queue/generation/current-todo/assignment.json`
- Lock: `private_automation/queue/generation/current-todo/in-progress.json`

The public dispatcher chooses the next queued customer and writes the inbox.
A worker handles only that assignment. The first worker that commits the lock
to the existing private `chatgpt-worker` branch owns the job; competing
non-forced updates lose and must stand down.

The lock contains `job_id`, `customer_key`, customer name, `worker_id`,
worker display name and email, a random UUID `lock_id`, `started_at_utc`,
and a fixed `expires_at_utc`. `worker_id` is a fresh UUID for the invocation
that acquires or reclaims the lock; it is not a stable runtime, account, or
GitHub user ID. Generate a separate fresh UUID for `lock_id`. Store account
display name and email separately, using `null` for values the runtime does
not expose; never guess them. Do not block lock acquisition when no stable
account identifier is available.

## Worker invocation log

The generator skill requires a durable per-invocation log before the worker reads the live assignment or lock. Logs live at:

`private_automation/queue/generation/worker-logs/<YYYY-MM-DD-UTC>/<invocation_id>.json`

The worker creates the initial `INVOCATION_STARTED` record only at startup-sequence step 4, after both documentation gates pass, and commits/read-backs it before assignment/lock inspection. A distinct `invocation_id` and `worker_id` are generated at startup-sequence step 3. The log path is keyed by `invocation_id`; the fresh per-invocation `worker_id` is reused as the lock's `worker_id` if ownership is later acquired. A worker that stands down still leaves a committed log with `LOCK_DENIED` and terminal status `STOOD_DOWN_LOCK_HELD`.

Every subsequent lifecycle update appends to that invocation's event array and updates the same file. Use a tree-preserving, single-path commit against the latest private branch head and a non-forced compare-and-swap ref update; verify the exact committed file/blob. On a branch-head race, reread and rebuild from the new head without dropping or duplicating events. A log update never changes the assignment or lock and never grants ownership. The log is last-reported progress, not a heartbeat or proof of process liveness. The generator skill defines the event fields, required milestones, and logging-failure behavior.

## Acquire, resume, and reclaim

1. Read the live assignment and job record. If there is no `assigned` job,
   do nothing. Never choose from the full queue.
2. Resolve the private `chatgpt-worker` branch head and inspect a
   complete recursive Git tree (or an equivalent branch-pinned listing of
   `current-todo/`) before reading the live lock. Distinguish **path absence**
   from **read failure**:
   - If the exact path
     `private_automation/queue/generation/current-todo/in-progress.json`
     is absent from the verified tree/listing, there is no current lock.
     Treat this as the normal **no lock exists** state and proceed to create a
     fresh lock. Do not attempt to fetch a nonexistent file and do not report
     its 404 as an access failure.
   - If the path is present in the tree, retrieve that exact file pinned to
     the same resolved head. Try the GitHub connector file operation, then
     the Contents API, then raw content. A 404/error from one route is only
     that route's failure; continue to the next route. Verify returned path,
     blob SHA, and exact content against the tree entry. If every supported
     route fails or content cannot be verified, stop before production writes
     and report the path, head SHA, expected blob SHA, and each error.
   - If the tree/listing is unavailable, incomplete, or truncated such that
     absence cannot be established, do not infer that the lock is missing.
     Retry using a supported complete tree or exact directory listing. If
     absence still cannot be established, stop and report the tree/listing
     failure; never create a lock based only on a failed file fetch.
   - If the verified lock exists, apply the matching-owner and expiry rules
     below.
   - If no lock exists, create one with fresh UUIDs for `worker_id` and
     `lock_id`.
   - If an expired lock exists, first verify that the live assignment and job
     record still identify that same job as `assigned`. Replace it with a
     lock containing fresh UUIDs and a new 90-minute expiry.
3. Build the lock commit as a **tree-preserving single-path change**.
   Resolve and retain the exact latest branch-head commit and its complete,
   non-truncated recursive tree. Create the new Git tree with that commit's
   existing root tree as `base_tree`, and include only the lock path as the
   changed entry:
   - For a missing lock, add
     `private_automation/queue/generation/current-todo/in-progress.json`.
   - For an expired lock, replace only that exact path, using the observed
     lock blob as the expected prior value in the concurrency-safe update.
   Never create a root tree from a list containing only the lock file. Never
   omit `base_tree`, pass a partial recursive listing as the complete tree,
   or reconstruct the repository tree from selected files.
   
   Before creating the commit, retrieve the newly created tree recursively
   and verify it is complete and not truncated. Compare it with the source
   tree: every pre-existing path and blob/mode/type must remain identical
   except the lock path; a fresh lock adds exactly that one path, and an
   expired-lock replacement changes only that path. The assignment, job,
   schemas, README, results, failure events, workflows, and all unrelated
   repository content must be preserved. If any unrelated path is missing,
   changed, or cannot be compared, do not create the commit or update the
   branch. Rebuild from the verified latest head.
   
   Create the commit with the verified new tree and the exact source commit
   as its parent. Update the existing private branch using a non-forced,
   compare-and-swap ref update. This branch update is the acquisition/reclaim
   point. After it succeeds, resolve the branch head and verify it points to
   the new commit and recheck the complete tree-preservation invariant before
   declaring ownership. If the update conflicts, reread the branch head,
   assignment, and lock tree state; rebuild from the new head, never replay a
   stale commit. If another unexpired lock won, stand down.
4. Save the live job ID, lock ID, output directory, candidate digests, and
   completed phases in the local `evidence/run-state.json` checkpoint before
   production work.

## Lease and fencing rules

The lock expires 90 minutes after it starts. There are no claim epochs,
heartbeats, renewal files, periodic renewals, or per-customer locks. Expiry is
a hard processing limit and permits reclaim; it is not proof the old process
stopped.

Never extend, manually delete, or reuse an expired lock. A successful
replacement immediately fences the old `lock_id`: the old invocation must
stop publishing. A worker must stop production writes as soon as its own lock
is no longer current. The public dispatcher leaves an expired lock and its
assignment in place so a worker can reclaim directly.

Lock expiry alone does not invalidate already-published work. The verifier
may accept evidence when its `job_id` and `lock_id` still match the current
assigned job and current lock, even if the lease has expired. Once a worker
replaces the lock, the old lock ID no longer matches and its evidence is
rejected.

## Continuation and downstream ownership

A retry by the same account may resume its unexpired lock when its email
matches, or when email is unavailable and its display name matches. Reuse the
exact lock identity and continue from saved work. If the lock has expired,
reclaim only through the replacement procedure above; never adopt the old
identity or require a runtime account ID.

After ownership is established, follow the [generation worker contract](../../../chatgpt_worker/GENERATION_WORKER_CONTRACT.md)
for the ordered workflow. The [evidence contract](evidence-contracts.md) owns
candidate checkpoint publication, evidence commits, digest semantics, upload
retries, manifest retention, and nonce authorization. Do not copy those
procedures here.

The verifier owns successful completion and cleanup. It validates the
lock-scoped evidence paths and delivered candidate HTML, then completes the
job and removes the matching lock and inbox assignment in one non-forced
private-branch update. That update races safely with reclaim: whichever update
reaches the branch first determines the current state, and the loser rereads
before retrying. Successful verification triggers the dispatcher to publish
the next assignment. The content-post batch Action stages the three verified
candidates together on `content-post/main` and maintains its shared inbox.
