# Generation worker contract

## Purpose and scope

The worker creates two standard independent website candidates (Forty and Story) for the one
customer assigned in
`hometownredesign/git-content-private:chatgpt-worker/private_automation/queue/generation/current-todo/assignment.json`.
The public dispatcher selects the customer. A worker processes only that live
assignment; it does not search or claim from the full queue.

This contract defines the worker's orchestration boundaries and identifies
the authoritative procedure for each operational concern. It intentionally
does not duplicate lock mechanics, upload mechanics, digest handling, retry
logic, or interruption-recovery steps.

## Candidate-set transition

Every job contains exactly two candidates: Forty (slot 1) and Story (slot 3). Landed is retired and unsupported. Generate, recover, QA, publish, and validate only Forty and Story; reject stale assignments that request Landed or any third candidate.

## Document authority

| Concern | Sole detailed authority |
| --- | --- |
| Scheduled invocation and instruction refresh | [Staggered worker task](STAGGERED_DAILY_WORKER_TASK.md) |
| Candidate generation, design requirements, static/browser QA | [Website POC generator skill](../skills/website-poc-generator/SKILL.md) |
| Assignment ownership, lock schema, 90-minute lease, resume, reclaim, fencing, concurrency | [Single-lock protocol](../skills/website-poc-generator/references/worker-lock-protocol.md) |
| Candidate checkpoint, worker QA report publication, SHA-256, Git blob SHA, upload ordering, retry rules, and nonce authorization | [Evidence contract](../skills/website-poc-generator/references/evidence-contracts.md) |
| Candidate repair, retest, and bounded regeneration | [Recovery procedures](../skills/website-poc-generator/references/recovery-procedures.md) |
| Output/Python/browser preflight, tool capability, transient runtime recovery | [Runtime capability matrix](../skills/website-poc-generator/references/chatgpt-runtime-capability-matrix.md) |

Do not copy a detailed procedure into this contract or the scheduled entrypoint.
If a rule changes, update its authoritative document and only adjust the
pointers or high-level sequence elsewhere.

## Required execution sequence

1. Refresh the current instructions and private queue documentation.
2. Read and validate the live assigned job. Do not choose a different job.
3. Complete the current-invocation read-only runtime and GitHub tool/schema
   preflight before acquiring or replacing a production lock. Do not perform
   synthetic GitHub writes; the first actual candidate blob is the write test.
4. Acquire or resume ownership only as defined by the single-lock protocol.
5. Before generating, inspect the complete current lock-scoped remote results tree
   and recover/verify any existing candidate blobs using the evidence contract.
   Missing local files are not proof of missing remote candidates. Generate only
   slots proven absent from both verified local storage and the complete remote
   tree; preserve every existing candidate blob identity.
6. Generate only genuinely missing Forty or Story slots, using the
   generator skill, then QA all final candidate bytes (including recovered
   candidates).
7. Run available native QA against the exact final candidate bytes and make
   only safe, bounded delivery-safety or obvious low-risk repairs. Preserve all quality findings against the exact
   final candidate bytes; unresolved non-safety findings produce PARTIAL, not
   a delivery stop.
8. Generate and validate native-qa.json locally from the final candidate bytes,
   then publish all assigned candidate HTML files and native-qa.json together in
   one tree/commit using the evidence contract. Read back and verify every
   published file before authorizing the public nonce.
9. Attempt best-effort deletion of temporary Files Library staging folders/files
   created for this production transfer. Record any 401/403, timeout, deletion
   error, or unconfirmed result in the local checkpoint as PENDING or FAILED.
   Cleanup failure MUST NOT block final ownership revalidation or nonce delivery.
   Do not loop retries, create replacement staging folders, or delete unrelated
   Library content or local candidate outputs.
10. Revalidate the live assignment and lock, then send the authorized nonce
   once by updating the opaque `signal.json` on the existing public
   `worker-evidence-ready` branch. That signal contains no customer data; its
   push is the configured GitHub Actions workflow trigger. Do not call an
   Actions workflow-dispatch API or otherwise operate the workflow.
11. GitHub Actions independently validates the candidate-and-QA commit and worker QA
   report, creates the manifest/evidence package in its own workspace, and
   uploads that package as a seven-day Actions artifact. A distinct finalizer
   Actions job downloads that artifact, revalidates the live assignment and
   lock, and completes the fenced job. The verifier owns job completion,
   matching lock/inbox cleanup, and dispatch of the next assignment.
12. After nonce publication, observe the exact matching GitHub Actions
    run using bounded read-only calls. Match it to the job ID, lock ID, nonce,
    and checkpoint commit; inspect run/job status, annotations, and validator
    logs only. If the validator identifies a repairable checkpoint defect,
    follow the bounded self-repair and fresh-nonce procedure in the evidence
    contract. Do not dispatch, cancel, rerun, or otherwise mutate Actions;
    do not create/upload artifacts or write queue, assignment, lock, or
    finalizer state. Wait for the separate finalizer and use the authoritative
    private job record to distinguish `NONCE_SENT`, `AWAITING_VERIFIER`,
    and `VERIFIER_COMPLETED`. Report success only after the verifier confirms
    completion.

The sequence is ordered. Do not skip a gate or infer success from a local file,
a prepared payload, or an attempted API call.

## Non-negotiable worker boundaries

- One global `current-todo/in-progress.json` lock serializes generation.
- Work only on the current assigned job and its lock-scoped output paths.
- Do not modify the queue, assignment, job completion state, or dispatcher.
- Do not extend or manually clear a lock, or publish after ownership is lost.
- Do not create branches, create/upload Actions artifacts, call the Actions
  artifact API or workflow-dispatch API, or expose customer data in public
  commits/signals. The only permitted public signal is the authorized opaque
  nonce update to `signal.json` on the existing `worker-evidence-ready`
  branch. The worker has no artifact-publication responsibility.
- After nonce publication, only the bounded read-only Actions
  observation and validator self-repair explicitly defined in the evidence
  contract are permitted. Do not dispatch or mutate Actions, complete jobs,
  promote candidates, deploy sites, or perform the `content-post` handoff.
- Never claim a QA, publication, verification, or completion result that did
  not actually occur. Preserve completed safe work and report exact blockers.

## Failure handling and automation boundary

## Recurring worker schedule is immutable

The recurring Website POC worker schedule is not part of the worker's task
state and must never be managed by a worker. This rule is unconditional and
applies after every outcome: success, partial success, failure,
blocked/preflight failure, API or connector error, claim conflict, timeout,
or an invocation that cannot find eligible work.

- Never pause, disable, stop, cancel, delete, skip, snooze, or reschedule the
  recurring task.
- Never edit its recurrence, enabled/paused state, next-run time, or any other
  scheduler setting.
- Never call a scheduler or automation control to change, suspend, or restore
  the schedule. Do not pause it and do not attempt to resume it.
- A successful job return ends only the current invocation; the next
  scheduled invocation must remain enabled and run normally.
- A failed or blocked invocation ends only that attempt. Report the precise
  outcome and recovery state, preserve job/lock state under the applicable
  ownership rules, and allow the next scheduled invocation to run normally.
- Do not condition schedule behavior on inbox contents, job return status, or
  whether an error occurred.

The worker may stop the current invocation for a documented safety condition,
such as lost ownership or an unexpired competing lock. That never authorizes
stopping or changing the recurring schedule. Schedule management is entirely
outside the worker's authority.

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

For private queue documentation, use the authenticated GitHub connector as
specified in the scheduled worker entrypoint. A failed Web Search/web retrieval
route or a single file-fetch 404 is a retrieval-route failure, not proof of
missing documentation or repository permissions. Continue the supported
connector fallbacks against the same verified branch head; do not read or
modify production state until the required documentation is retrieved and
integrity-verified. Preserve the assignment, lock, and queue state when this
read-only gate cannot be completed.

## Standalone simulation

A local-only simulation may use the private simulation schema and a reachable,
non-customer business website. It writes only to a fresh local output folder,
requires `native_qa_status: PASS`, and verifies every submitted candidate digest.
It does not acquire the production lock, read or change production jobs, write
to production results/evidence refs, or send the public nonce.


## End-to-end completion invariant

Candidate publication is not completion. The worker generates native-qa.json
and publishes it in the same commit as the submitted candidate HTML files. The
worker verifies exact decoded bytes, byte counts, SHA-256 values, and Git blob IDs
for every published file; native-qa.json additionally passes duplicate-key-safe
parsing, semantic equality, report schema, job/lock identity, candidate
references, and improvement-log completeness. Production-transfer Files Library staging cleanup is best-effort housekeeping,
recorded separately, and never a prerequisite for the final live assignment/lock
check or nonce.

The worker's production-write responsibility ends at the authorized
nonce handoff. Afterward, it may only observe the matching Actions run
read-only and perform the bounded validator-directed checkpoint repair
defined in the evidence contract. GitHub Actions—not the worker—independently
certifies the exact candidate-and-QA publication,
validates the worker-authored QA report, and confirms the report's candidate
digests match the committed HTML. The validator creates the manifest and
evidence package in its own workspace and uploads that package as a seven-day
GitHub Actions artifact. A separate finalizer Actions job downloads the
artifact, independently revalidates the live assignment and lock immediately
before completion, and completes the fenced job. The validator does not
generate or repair native-qa.json. The worker must never create, upload, or
manage Actions artifacts.

Candidate publication operations are checkpointed independently: blob
creation, tree creation, commit creation, and branch-ref update. Preserve
successful returned SHAs and resume from the last verified object. Publish
all submitted candidate files plus native-qa.json in one tree/commit; do not publish the QA report in a second
commit or regenerate verified candidates because a later validation step
failed.

While the current assignment and lock remain valid, do not return a terminal
blocked outcome while any required safe operation or supported recovery
remains. If the invocation is interrupted, preserve the checkpoint and let
the next authorized invocation resume the same assignment after revalidating
the lock. Never switch to another customer or write after lock loss. A
genuine hard stop must identify the observed safety, ownership, quota,
storage, or capability condition and the exact last successful phase.

The worker does not manually complete jobs or bypass the verifier. Its
furthest lifecycle state must be recorded explicitly as
CANDIDATES_AND_QA_PUBLISHED, NONCE_SENT, AWAITING_VERIFIER, or
VERIFIER_COMPLETED. Only the last is a completed job. A nonce update is a
successful handoff to the verifier, not proof that the verifier has finished.
