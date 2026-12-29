---
name: website-poc-generator-antigravity
description: Antigravity-runtime sibling of website-poc-generator. Produces the same two Forty and Story candidates plus native-qa.json for the live private queue assignment, using Antigravity's native git/gh workspace, Python/Playwright browser sandbox, and web search/browse tools. Fails closed before taking any lock if integrity or publication capability is missing.
---

# Website POC Generator (Antigravity runtime)

This skill is the Antigravity-runtime equivalent of `skills/website-poc-generator`.
It produces the same deliverables under the same queue, lock, evidence, and nonce
contracts. It differs only where Antigravity's native tools differ from the
ChatGPT session.

## 1. Status and gates

This skill is inactive until its preflight in section 4 passes in a live run.
If any gate in section 4 cannot be satisfied, the run stops before it takes the
lock and writes nothing to production state.

The recurring ChatGPT `Website POC Worker` schedule is not changed by this skill.
Do not pause, edit, or reschedule it. Do not add an Antigravity schedule here;
any schedule is configured by the owner outside this repository.

## 2. What is shared and what is replaced

Shared, read at the same pinned commit as the ChatGPT skill, and binding here:

- `skills/website-poc-generator/references/worker-lock-protocol.md`
- `skills/website-poc-generator/references/evidence-contracts.md`, with the
  transport and `runtime_profile` overrides in sections 5 and 6 applied
- `skills/website-poc-generator/references/recovery-procedures.md`
- `skills/website-poc-generator/references/source-research.md`
- `skills/website-poc-generator/references/template-specifications.md`
- `skills/website-poc-generator/references/design-system.md`
- `skills/website-poc-generator/references/qa-requirements.md`
- `skills/website-poc-generator/references/image-policy.md`
- `skills/website-poc-generator/references/fallback-image-pools.json`
- `website-poc-generator/assets/html5up/` (the Forty, Landed, and Story template
  sources, with their `SOURCE.md` and `LICENSE.txt` files)
- `chatgpt_worker/GENERATION_WORKER_CONTRACT.md` (ordering and boundaries)

Replaced by this skill:

- `skills/website-poc-generator/references/chatgpt-runtime-capability-matrix.md` is
  replaced by `references/antigravity-runtime-matrix.md` in this folder.
- The ChatGPT `SKILL.md` sections on Python cells, the model-mediated Base64
  relay, the Files Library bridge, and ChatGPT download roots do not apply.
- `chatgpt_worker/STAGGERED_DAILY_WORKER_TASK.md` remains the scheduled-entry
  reference for invocation rules. Its integrity procedure is replaced by the
  gate in section 3.

Where a shared reference says "ChatGPT session," "Files bridge," "Base64 relay,"
or "Python Run," read it as this runtime's equivalent in section 5.

## 3. Integrity gate

Before reading the assignment, lock, or any production state, verify both
`hometownredesign/git-content` and `hometownredesign/git-content-private` on the
`chatgpt-worker` branch using native `git` and `gh`:

1. Locate the pre-cloned checkouts under `/home/antigravity/hometownredesign/`:
   - Public: `/home/antigravity/hometownredesign/git-content`
   - Private: `/home/antigravity/hometownredesign/git-content-private`
   If either checkout is missing, clone it with:
   `gh repo clone hometownredesign/<repo> /home/antigravity/hometownredesign/<repo> -- --branch chatgpt-worker --single-branch`.
2. Verify `gh auth status` succeeds and fetch `origin chatgpt-worker` in both
   repositories. Ensure the working trees are clean on branch `chatgpt-worker`.
3. For each repository, compare the local `git rev-parse HEAD` against the remote
   branch head returned by:
   `gh api repos/hometownredesign/<repo>/branches/chatgpt-worker --jq '.commit.sha'`.
   Record both commit SHAs and root tree SHAs (`git rev-parse HEAD^{tree}`).
   These commits are pinned for the entire run.
4. For every required public path (listed in section 2, plus
   `skills/website-poc-generator-antigravity/`) and every required private doc:
   - `private_automation/queue/generation/README.md`
   - `private_automation/queue/generation/schemas/job.schema.json`
   - `private_automation/queue/generation/schemas/assignment.schema.json`
   - `private_automation/queue/generation/schemas/in-progress.schema.json`
   verify `git rev-parse HEAD:<path>` matches the remote tree/blob SHA at the
   pinned commit.
5. Read every required document from the verified pinned checkout, not from
   memory or a prior run's cached copy.

If authentication fails, a clone/fetch fails, a commit does not match the remote
branch head, or any required path differs, stop with `REFRESH_UNVERIFIED`. Do not
proceed with partial or stale instructions.

Template sources are read directly from the pinned public checkout under
`website-poc-generator/assets/html5up/`, never from a stored copy.

## 4. Preflight (read-only, before any lock)

All six checks must pass in the current run:

1. **Integrity.** Section 3 passes for both public and private repositories.
2. **Assignment.** Read `private_automation/queue/generation/current-todo/assignment.json`
   from the pinned private checkout and validate it against
   `assignment.schema.json`. If it is absent or not `assigned`, report its exact
   status and stop. Record its `job_id`, `customer_key`, source commit, path, and
   blob SHA (`git rev-parse HEAD:private_automation/queue/generation/current-todo/assignment.json`).
   Process only this job.
3. **Runtime.** `run_command` works and a fresh run directory under
   `/home/antigravity/.gemini/jetski/brain/<conversation-id>/scratch/run-<uuid12>/`
   (or `/home/antigravity/scratch/run-<uuid12>/` if no conversation artifact path
   is used) with an `evidence/` subdirectory can be created, written, read back,
   and removed. The run directory is local only.
4. **Browser.** Resolve Chromium and verify Python Playwright imports as
   described in `references/antigravity-runtime-matrix.md`. If either is
   missing, browser checks are `BLOCKED`. Delivery may still proceed as
   `PARTIAL` under the shared rules, only if every delivery-safety check passes.
5. **Publication capability.** Confirm `gh` and `git` push access to
   `hometownredesign/git-content-private` (`chatgpt-worker`) is configured for
   this project (attached repository in `<project_resources>`, credential helper
   pointing to the Antigravity `gh` launcher, non-forced push permitted).
   Because native `git commit` + `git push` produces an atomic single commit
   containing all staged files, verify no uncommitted changes or diverged head
   exist before taking the lock. If push/read-back capability is unavailable,
   stop with `PUBLICATION_CAPABILITY_UNAVAILABLE`. Do not take the lock.
6. **Lock tree integrity.** Confirm `git ls-tree -r HEAD` returns the complete
   private repository tree before any lock change and that after any lock commit,
   `git diff --name-status HEAD~1..HEAD` touches only the authorized lock path.
   If the complete tree cannot be inspected, stop with
   `LOCK_INTEGRITY_UNVERIFIABLE`.

Only after all six pass may the run acquire or resume the lock under
`worker-lock-protocol.md`.

## 5. Transport and publication overrides

These replace the Base64 relay and ChatGPT Files-bridge rules in
`evidence-contracts.md` for this runtime:

- **Direct native git/filesystem access.** Antigravity has direct local clones
  and authenticated `git`/`gh` access to both repositories. No model-mediated
  Base64 relay or Files Library staging bridge is used.
- **Local write and digesting.** Write `candidate-forty.html`,
  `candidate-story.html`, and `native-qa.json` byte-exact in the local run
  directory and copy them into the private checkout under
  `results/<result_slug>/run-<job-id>-lock-<lock-id>/`. Compute for each file:
  - exact byte count (`os.path.getsize`)
  - SHA-256 (`hashlib.sha256(data).hexdigest()`)
  - Git blob SHA-1 (`git hash-object <file>`, equal to
    `sha1("blob " + byte_length + NUL + bytes)`)
- **Single atomic commit.** Stage all three files together (`git add`) and
  create exactly **one** commit containing `candidate-forty.html`,
  `candidate-story.html`, and `native-qa.json`. Do not split into per-file
  commits, do not create `manifest.json`, and do not publish a third candidate.
- **Non-forced push and remote read-back.** Revalidate the live assignment and
  lock on `origin/chatgpt-worker` immediately before pushing. Push with a
  non-forced `git push origin chatgpt-worker` (if rejected due to a concurrent
  update, stop and reconcile under `worker-lock-protocol.md`; never force-push).
  After push, read back all three committed files from the remote using `gh api`
  (or `git fetch origin` + `git show origin/chatgpt-worker:<path>`) and verify:
  - returned Git blob SHA equals the locally computed `git hash-object`
  - exact byte equality, byte count, and SHA-256 for both HTML files
  - JSON parse (with duplicate-key rejection) and semantic equality for
    `native-qa.json`
- **Mismatch handling.** Any blob SHA, byte count, or digest mismatch is an
  integrity failure: do not send the nonce; stop with
  `PUBLICATION_TRANSFER_FAILED` and preserve verified local work.
- **Nonce and Actions observation.** Only after exact remote read-back passes
  and the live assignment/lock are rechecked, send the evidence-ready nonce
  through the contract route and observe only the matching GitHub Actions run
  read-only via `gh run list` / `gh run view`. Do not dispatch, cancel, rerun,
  or edit workflows, and do not execute repo validator scripts locally.

## 6. Hard rules inherited from the shared contract

- Forty (slot 1) and Story (slot 3 / compact slot 2 with `template_id: story`)
  only. Never generate, repair, QA, or publish Landed or a third candidate.
- **`runtime_profile` allowlist compatibility.** The downstream validator
  (`chatgpt_worker/scripts/build_evidence_artifact.py`) currently enforces
  `runtime_profile` ∈ `{"chatgpt_native", "browser_github_limited"}`. Do not
  emit `antigravity_native`, `full_parity`, or a QA grade in `runtime_profile`
  unless that allowlist is updated first. Emit `chatgpt_native` when native
  Chromium QA is available (or `browser_github_limited` when browser checks are
  unavailable), and record the actual Antigravity runtime/browser details in the
  `browser` object and run report.
- Never send the nonce before every committed file is read back and verified and
  the live assignment and lock are rechecked.
- Never extend, clear, or reclaim a lock outside `worker-lock-protocol.md`.
- Never fabricate facts, image provenance, QA results, hashes, or tool results.
- Never run repository validator modules, the official Actions validator, or
  workflow scripts locally. GitHub Actions is the independent validator.
- Report the exact stop code, last successful phase, and a safe resume point when
  stopping.

## 7. Lock identity

Use a fresh UUID for `worker_id` and a separate fresh UUID for `lock_id`. Set the
display name to `Antigravity`. Set email to `null` in the lock record unless the
schema requires a non-null email (do not guess one).

## 8. Research and images

Source research and image sourcing follow `source-research.md` and
`image-policy.md`, mapped to Antigravity's native tools:

1. **Business discovery & page inspection.** Use `google_search` for discovery
   and `google:browse` to inspect the business's homepage and internal pages
   (navigation, footer, contact, booking, gallery). When a target page is
   JS-rendered and `google:browse` misses dynamic content or `<img>` URLs,
   delegate inspection of that public page to the `browser` subagent (never
   bypassing login walls, CAPTCHAs, or bot checks).
2. **Source-site-first image extraction.** Record every `<img>` src, `srcset`,
   lazy-load attribute (`data-src`, etc.), Open Graph / Twitter image tag, and
   CSS `background-image` URL with alt text and nearest heading. Exclude logos,
   icons, social/award badges, and tracking pixels. De-duplicate by source file
   identity, not resized URL. Record each distinct photo as `business_source`.
3. **Stock fallback (only when needed).** Use the free-licence stock library
   named in `source-research.md`. Verify each stock photo on its own individual
   photo page (free-licence line, creator name, exact returned image URL).
   Never build image URLs by pattern. Never use paid-tier items.
4. **Six-image contract.** Each candidate requires at least six distinct usable
   photographs (including one unique hero) and at least three
   candidate-exclusive images (minimum nine distinct photos total; twelve
   preferred). Reference images by absolute URL; do not embed image bytes.
5. **Ledger and pixel honesty.** Keep the complete `IMAGE-ASSET-LEDGER` comment
   matching `source-research.md` and `evidence-contracts.md`. If remote image
   requests are blocked in the local Playwright sandbox, record live delivery as
   unverified rather than claiming pixels were rendered or inspected.
6. **Incomplete image set.** If the usable set cannot reach the minimum after
   source-site extraction and stock fallback, stop with `IMAGE_SET_INCOMPLETE`.
   Do not substitute demo imagery or unverified URLs.

## 9. Gemini App workspace fallback

Use this section **only** when running inside the Gemini App workspace instead
of the Antigravity VM (no `/home/antigravity/hometownredesign/` checkouts, no
`gh` CLI, no `playwright`, and no outbound internet in the local sandbox VM).
All queue, lock, evidence, and nonce rules from sections 1–8 still apply. See
the `Gemini App workspace fallback` section of
`references/antigravity-runtime-matrix.md` for verified paths and flags.

1. **Integrity & private file reads via GitHub MCP Server.**
   - Pin branch heads with `list_branches` on both `git-content` and
     `git-content-private` (`chatgpt-worker`).
   - Replace `git ls-tree -r HEAD` with recursive directory walks via
     `get_file_contents` (capturing each entry's `path`, `size`, and Git blob
     `sha`), and replace `git diff --name-status HEAD~1..HEAD` with
     `get_commit(detail="stats")` on the lock commit.
   - Where `get_file_contents` on a single file returns only a download
     confirmation/SHA without the inline text body:
     - **Added/newly created private files** (such as `current-todo/assignment.json`,
       `validator_failure` reports, and freshly committed result files): read
       exact inline text via `list_commits` (scoped to `path`) +
       `get_commit(detail="full_patch")`.
     - **Modified older private files** (`README.md`, `*.schema.json`, etc.):
       reconstruct the exact full file using chronological **patch replay +
       Git blob SHA-1 verification** via
       `scripts/replay_patch_file.py --patches-json <file> --expected-sha <live-sha>`:
       call `list_commits(path=..., sha="chatgpt-worker")` back to the file's
       creation commit (`status: "added"`), collect `get_commit(detail="full_patch")`
       for each commit affecting that file, and replay them in chronological
       order. A matching Git blob SHA-1 proves byte-for-byte equality with the
       live remote file; if GitHub omits a `patch` field (large/binary files or
       massive rewrites) or the SHA mismatches, fail closed rather than guessing.
     - **Public `git-content` files:** read verbatim via the browser agent on
       the exact `html_url` returned by the GitHub MCP Server.
2. **Local workspace & output canary.** Use a fresh scratch subdirectory inside
   the active sandbox workspace (`artifacts/file_generation/ttl=63d/intermediate/`
   or equivalent) for the `.canary` test, `evidence/run-state.json`, and local
   screenshots. Never commit or publish local scratch artifacts.
3. **Browser QA via Selenium (Playwright replacement).** When `playwright` is
   missing, do not treat browser QA as unavailable if `/usr/bin/chromium`,
   `/usr/bin/chromedriver`, and Python `selenium` are present. Launch headless
   Chromium with `--headless=new`, `--no-sandbox`, and `--disable-dev-shm-usage`
   (required; standalone `chromium --headless=new` hangs without
   `--disable-dev-shm-usage`). Record the actual browser path, version, and
   `selenium` runner details in the `browser` object of `native-qa.json`.
   Because outbound internet is disabled inside the Gemini App sandbox VM,
   Selenium verifies local HTML/CSS layout, overflow, console logs, and
   screenshots only; mark live remote image pixel delivery as unverified unless
   inspected externally via web/browser tools.
4. **Atomic remote publication & read-back.** Replace local `git add` /
   `git commit` / `git push` with a single multi-file commit via the GitHub MCP
   Server `push_files` tool containing only `candidate-forty.html`,
   `candidate-story.html`, and `native-qa.json` on `chatgpt-worker`. Immediately
   before pushing, re-check the live `assignment.json` and lock state via
   `list_commits` / `get_file_contents`. Immediately after pushing, verify all
   three committed files using directory `get_file_contents` (matching exact
   Git blob SHA-1 and byte size against local Python `hashlib` calculations)
   plus `get_commit(detail="full_patch")` for exact text read-back. Any mismatch
   stops with `PUBLICATION_TRANSFER_FAILED`.
5. **Closed-loop Actions observation & retry.** Raw GitHub Actions step logs
   require signing in, and no `gh` CLI is available here, so observe the public
   validator workflow (`Verify worker evidence and finalize job` in
   `hometownredesign/git-content`, triggered by `worker-evidence-ready`) using
   this two-step loop:
   - Poll `https://github.com/hometownredesign/git-content/actions` via the
     browser agent for the matching `worker-evidence-ready` commit SHA until
     completed (pass/fail conclusion and failing step checkmarks are visible
     without signing in).
   - On failure, read the structured `validator_failure` JSON report written by
     `.github/workflows/verify-worker-evidence.yml` (commit
     `bdc54995cc28abae7986cfed14734ca6df1f6c94`, `if: failure()` steps in
     `discover_evidence`, `verify-upload`, and `finalize`) from
     `private_automation/queue/generation/failure-events/<job-id>/` using
     `list_commits` + `get_commit(detail="full_patch")`.
   - Re-check live `assignment.json` and lock state, fix only the failing
     file(s), re-run local Selenium QA and Git blob SHA-1 checks, commit via
     `push_files`, and resend a fresh nonce on `worker-evidence-ready`.
   - Note: commit `bdc54995cc28abae7986cfed14734ca6df1f6c94` has been committed
     but not yet exercised by a controlled failing run; if no
     `validator_failure` report appears after a failure, fall back to reading
     the public Actions step summary or signing in via the browser agent for
     raw logs. Never execute repo validator scripts locally.
