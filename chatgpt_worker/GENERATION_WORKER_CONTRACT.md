# Generation worker contract

## Purpose and scope

The worker creates exactly three independent website candidates for the one
customer assigned in
`git-content-private:chatgpt-worker/private_automation/queue/generation/current-todo/assignment.json`.
The public dispatcher selects the customer. A worker processes only that live
assignment; it does not search or claim from the full queue.

This contract defines the worker's orchestration boundaries and identifies
the authoritative procedure for each operational concern. It intentionally
does not duplicate lock mechanics, upload mechanics, digest handling, retry
logic, or interruption-recovery steps.

## Document authority

| Concern | Sole detailed authority |
| --- | --- |
| Scheduled invocation and instruction refresh | [Staggered worker task](STAGGERED_DAILY_WORKER_TASK.md) |
| Candidate generation, design requirements, static/browser QA | [Website POC generator skill](../skills/website-poc-generator/SKILL.md) |
| Assignment ownership, lock schema, 90-minute lease, resume, reclaim, fencing, concurrency | [Single-lock protocol](../skills/website-poc-generator/references/worker-lock-protocol.md) |
| Candidate checkpoint, QA report publication, SHA-256, Git blob SHA, upload ordering, retry rules, server-generated manifest, nonce authorization | [Evidence contract](../skills/website-poc-generator/references/evidence-contracts.md) |
| Candidate repair, retest, and bounded regeneration | [Recovery procedures](../skills/website-poc-generator/references/recovery-procedures.md) |
| Output/Python/browser preflight, tool capability, transient runtime recovery | [Runtime capability matrix](../skills/website-poc-generator/references/chatgpt-runtime-capability-matrix.md) |

Do not copy a detailed procedure into this contract or the scheduled entrypoint.
If a rule changes, update its authoritative document and only adjust the
pointers or high-level sequence elsewhere.

## Required execution sequence

1. Refresh the current instructions and private queue documentation.
2. Read and validate the live assigned job. Do not choose a different job.
3. Complete the current-invocation preflight before acquiring or replacing a
   production lock.
4. Acquire or resume ownership only as defined by the single-lock protocol.
5. Generate Forty, Landed, and Story using the generator skill.
6. Pass the minimum candidate gate and publish the candidate checkpoint using
   the evidence contract.
7. Run available native QA and make only safe, bounded delivery-safety or
   obvious low-risk repairs. Preserve all quality findings against exact final
   candidate bytes; unresolved findings produce PARTIAL, not a delivery stop.
8. Wait for the dedicated GitHub Actions QA finalizer to generate, commit,
   and independently verify the final PASS/PARTIAL QA report beside the three
   candidates. Confirm its exact workflow run and report read-back before
   authorizing the public nonce. The separate post-nonce validator creates
   and publishes the retention manifest and evidence package.
9. After nonce publication, use bounded read-only checks of the authoritative
   private job record (when available) to distinguish `NONCE_SENT`,
   `AWAITING_VERIFIER`, and `VERIFIER_COMPLETED`. The public verifier owns
   job completion, matching lock/inbox cleanup, and dispatch of the next
   assignment. Never mutate queue state or inspect/manipulate downstream
   Actions. Report success only after the verifier confirms completion.

The sequence is ordered. Do not skip a gate or infer success from a local file,
a prepared payload, or an attempted API call.

## Non-negotiable worker boundaries

- One global `current-todo/in-progress.json` lock serializes generation.
- Work only on the current assigned job and its lock-scoped output paths.
- Do not modify the queue, assignment, job completion state, or dispatcher.
- Do not extend or manually clear a lock, or publish after ownership is lost.
- Do not create branches or expose customer data in public commits/signals.
- Do not inspect downstream Actions, complete jobs, promote candidates,
  deploy sites, or perform the `content-post` handoff.
- Never claim a QA, publication, verification, or completion result that did
  not actually occur. Preserve completed safe work and report exact blockers.

## Standalone simulation

A local-only simulation may use the private simulation schema and a reachable,
non-customer business website. It writes only to a fresh local output folder,
requires `native_qa_status: PASS`, and verifies all three candidate digests.
It does not acquire the production lock, read or change production jobs, write
to production results/evidence refs, or send the public nonce.


## End-to-end completion invariant

Candidate publication is not completion. A job is complete only when the
existing verifier/finalizer has confirmed the authoritative job record as
completed. The dedicated GitHub Actions QA finalizer must generate, publish, and verify
`native-qa.json` beside the three candidates. The worker must confirm that
finalizer result before sending the nonce; a PARTIAL QA classification does
not waive either step.

Candidate publication operations are checkpointed independently: blob
creation, tree creation, commit creation, and branch-ref update. Preserve
successful returned SHAs and resume from the last verified object. The QA
finalizer owns report generation, byte/hash calculation, report commit, and
read-back verification; the worker must not upload or reconstruct the report.
Do not regenerate or re-upload verified candidates because finalization failed.

While the current assignment and lock remain valid, do not return a terminal
blocked outcome while any required safe operation or supported recovery
remains. If the invocation is interrupted, preserve the checkpoint and let
the next authorized invocation resume the same assignment after revalidating
the lock. Never switch to another customer or write after lock loss. A
genuine hard stop must identify the observed safety, ownership, quota,
storage, or capability condition and the exact last successful phase.

The worker does not manually complete jobs or bypass the verifier. Its
furthest lifecycle state must be recorded explicitly as
`CANDIDATES_PUBLISHED`, `QA_PUBLISHED`, `NONCE_SENT`,
`AWAITING_VERIFIER`, or `VERIFIER_COMPLETED`. Only the last is a completed
job. A nonce update is a successful handoff to the verifier, not proof that
the verifier has finished.
