# Staggered ChatGPT worker task

This file is the scheduled-worker entrypoint, not a second operating manual.
The public dispatcher publishes the next eligible customer to the private
`current-todo/assignment.json` inbox. Workers process only that assignment;
they never search the full queue or choose a customer.

## Every run

1. Before reading the assignment, lock, or doing production work, fetch the
   current `chatgpt-worker` branch-head copies of:
   - this entrypoint;
   - `chatgpt_worker/GENERATION_WORKER_CONTRACT.md`;
   - `skills/website-poc-generator/SKILL.md`.
   Follow the fetched versions, not cached or older copies. Record the branch
   and commit SHA when available; otherwise record fetched blob SHAs and the
   metadata limitation. Read the live private queue README and schemas from
   `git-content-private` before reading the assignment or lock. If current
   instructions or required queue documentation cannot be fetched, make no
   production changes and report the exact failed read.
2. Read the live private assignment. If it is missing or not `assigned`,
   report `no assignment` and stop.
3. Follow the generation worker contract for the invocation sequence and
   authority boundaries. Follow the generator skill for source research,
   candidate generation, and native QA.
4. Treat the linked references as the sole detailed procedures:
   - [Lock lifecycle and fencing](../skills/website-poc-generator/references/worker-lock-protocol.md)
   - [Candidate/evidence publication, digests, retries, and nonce](../skills/website-poc-generator/references/evidence-contracts.md)
   - [Candidate repair and bounded regeneration](../skills/website-poc-generator/references/recovery-procedures.md)
   - [Runtime preflight and tool recovery](../skills/website-poc-generator/references/chatgpt-runtime-capability-matrix.md)
5. Process the assigned job through the complete authorized lifecycle in the
   generation worker contract: preflight, lock-safe generation and QA,
   four-file publication, committed-file read-back, production Files Library
   staging cleanup and confirmation, final ownership revalidation, and one
   nonce handoff. Do not stop after candidates are generated or committed
   while a required safe phase remains. Pause only for a genuine hard blocker
   (such as lost ownership, an unsafe candidate, unavailable required storage,
   or an unresolvable capability/permission failure); preserve verified work
   and report the exact blocker and resumable phase. Never select another job,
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

