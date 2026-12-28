---
name: website-poc-generator-claude
description: Claude-runtime sibling of website-poc-generator. Produces the same two Forty and Story candidates plus native-qa.json for the live private queue assignment, using Claude's GitHub connector and bash sandbox. Fails closed before taking any lock if integrity or publication capability is missing.
---

# Website POC Generator (Claude runtime)

This skill is the Claude-runtime equivalent of `skills/website-poc-generator`. It
produces the same deliverables under the same queue, lock, evidence, and nonce
contracts. It differs only where Claude's tools differ from the ChatGPT session.

## 1. Status and gates

This skill is inactive until its preflight in section 4 passes in a live run.
If any gate in section 4 cannot be satisfied, the run stops before it takes the
lock and writes nothing to production state.

The recurring ChatGPT `Website POC Worker` schedule is not changed by this skill.
Do not pause, edit, or reschedule it. Do not add a Claude schedule here; the
schedule is configured by the owner outside this repository.

## 2. What is shared and what is replaced

Shared, read at the same pinned commit as the ChatGPT skill, and binding here:

- `skills/website-poc-generator/references/worker-lock-protocol.md`
- `skills/website-poc-generator/references/evidence-contracts.md`, with the
  transport overrides in section 5 applied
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
  replaced by `references/claude-runtime-matrix.md` in this folder.
- The ChatGPT `SKILL.md` sections on Python cells, the Files Library bridge, and
  ChatGPT download roots do not apply.
- `chatgpt_worker/STAGGERED_DAILY_WORKER_TASK.md` remains the scheduled-entry
  reference for invocation rules. Its integrity procedure is replaced by the
  gate in section 3.

Where a shared reference says "ChatGPT session," "Files bridge," or "Python Run,"
read it as this runtime's equivalent in section 5.

## 3. Integrity gate

Before reading the assignment, lock, or any production state, clone the public
repository and verify it with git:

1. Clone with `git clone --branch chatgpt-worker --single-branch
   https://github.com/hometownredesign/git-content.git`.
2. Record the commit with `git rev-parse HEAD` and the root tree with
   `git rev-parse HEAD^{tree}`. The commit must match the branch head that the
   connector reports. Use that commit as the pinned commit for the whole run.
3. For each required path (every file and folder listed in section 2, plus
   `skills/website-poc-generator-claude/`), compare `git rev-parse HEAD:<path>`
   with the tree or blob SHA the connector reports for that path at the pinned
   commit. Every path must match.
4. Read the required files from the clone at the pinned commit, not from
   memory or from a cached copy.

If the clone fails, the commit does not match the connector's branch head, or any
required path differs, stop with `REFRESH_UNVERIFIED`. Do not fall back to a
connector-only check, and do not proceed with partial data.

The pinned commit also covers the template sources. Templates are read from the
clone, never from a stored copy.

Then read the private documentation at `hometownredesign/git-content-private`,
branch `chatgpt-worker`, using the same pinned-read rule:

- `private_automation/queue/generation/README.md`
- `private_automation/queue/generation/schemas/job.schema.json`
- `private_automation/queue/generation/schemas/assignment.schema.json`
- `private_automation/queue/generation/schemas/in-progress.schema.json`

The private repository cannot be cloned from the sandbox. Read those files through
the connector, and confirm each returned blob SHA is the value the connector
reports for that path at the pinned commit.

## 4. Preflight (read-only, before any lock)

All of these must pass in the current run:

1. **Integrity.** Section 3 passes.
2. **Assignment.** Read `current-todo/assignment.json`. If it is absent or not
   `assigned`, report that and stop. Record its `job_id`, `customer_key`, and
   blob SHA. Process only this job.
3. **Runtime.** `bash_tool` works and a fresh run directory under
   `/home/claude/` can be created, written, read back, and removed. Record it.
   The run directory is local only.
4. **Browser.** Check for a Chromium executable and Python Playwright as described
   in `claude-runtime-matrix.md`. If either is missing, browser checks are
   BLOCKED. Delivery may still proceed as PARTIAL under the shared rules, but only
   if every delivery-safety check passes.
5. **Publication capability.** Confirm the connector can write a multi-file
   change as one commit (not one commit per file) and can read back blob SHAs.
   Per `claude-runtime-matrix.md`, the single-commit write must be proven
   before the lock is taken. If it cannot be proven, stop here with
   `PUBLICATION_CAPABILITY_UNAVAILABLE`. Do not take the lock.
6. **Lock tree integrity.** The lock commit must preserve every other path in the
   private branch. If the connector cannot read the complete tree before and after
   the change, the lock cannot be verified. Stop with `LOCK_INTEGRITY_UNVERIFIABLE`.

Only after all six pass may the run acquire or resume the lock under
`worker-lock-protocol.md`.

## 5. Transport and publication overrides

These replace the Base64 and Files-bridge rules in `evidence-contracts.md` for
this runtime:

- Candidate and report content is written first to the local run directory with
  `bash_tool`, byte-exact. Its Git blob SHA-1 is computed locally as
  `sha1("blob " + byte_length + NUL + bytes)`.
- The same exact content is then passed to the connector's multi-file commit.
  The connector's returned blob SHA must equal the locally computed one for each
  file. Any mismatch is an integrity failure: no commit, no nonce.
- The three files (`candidate-forty.html`, `candidate-story.html`,
  `native-qa.json`) are committed together under
  `results/<result_slug>/run-<job-id>-lock-<lock-id>/`. A per-file commit is not
  permitted.
- The Files Base64 bridge is not available here. If direct transfer fails, do not
  retry with a different encoding or split the payload. Stop with
  `PUBLICATION_TRANSFER_FAILED` and keep verified local work.
- Temporary Files staging cleanup does not apply.

## 6. Hard rules inherited from the shared contract

- Forty (slot 1) and Story (slot 3) only. Never Landed or a third candidate.
- Never send the nonce before every committed file is read back and verified and
  the live assignment and lock are rechecked.
- Never extend, clear, or reclaim a lock outside `worker-lock-protocol.md`.
- Never fabricate facts, image provenance, QA results, hashes, or tool results.
- Report the exact stop code, last successful phase, and a safe resume point when
  stopping.

## 7. Lock identity

Use a fresh UUID for `worker_id` and a separate fresh UUID for `lock_id`. Set the
display name to `Claude (scheduled)`. Set email to `null` because it is not
exposed; do not guess one.

## 8. Images (approved: hotlinked URLs, partial discovery)

This section applies after the lock is taken, during candidate generation. It
follows `source-research.md` and `image-policy.md` for selection rules, with the
overrides below.

**Discovery.**

1. Read the business's source pages with `web_fetch`. Only URLs that appeared in an
   earlier search or fetch result can be fetched.
2. Record every `<img>` URL found in the page markdown as a source image, with its
   page URL and alt text. This route misses `srcset`, lazy-load, Open Graph, and
   CSS background images. Record the limitation in the evidence:
   `discovery: web_fetch-markdown-img-only`.
3. Exclude logos, icons, social badges, award graphics, and tracking pixels. Do not
   use them as photographs.

**Fallback.**

4. When source photos are fewer than six usable images, search Pexels first and
   Unsplash second with `web_search`, one query per missing subject. Do not call the
   Pexels or Unsplash APIs; the sandbox cannot reach them.
5. A stock image is usable only when both of these were found in search or fetch
   results:
   - its exact image URL (for example `images.pexels.com/...` or `images.unsplash.com/...`), and
   - its own individual photo-page URL (for example `pexels.com/photo/<id>/` or `unsplash.com/photos/<slug>`), which shows that image.
   A grouped, collection, search, or category page never counts as a photo page, even
   if it displays the image. If either URL is missing, the image is not usable.
   Never build a URL by pattern, and never pair an image URL with a page that does not
   show it.
6. Creator and licence data often cannot be read from search snippets. Record
   `creator: not credited on source page` unless the photo page itself was fetched
   and shows it. Never guess a creator or licence.

**Hotlinking.**

7. Candidates reference each image by its absolute URL. Do not embed image bytes,
   and do not download images into the run directory.
8. Production pages therefore load their photos from third-party hosts. This is
   the same approach the ChatGPT worker takes, and it is an approved exception to
   standalone output for image URLs only. Scripts, stylesheets, and fonts remain
   self-contained.
9. Browser checks may report images as not loaded in the sandbox. Record them as
   `remote_images: UNAVAILABLE_SANDBOX_NETWORK` and do not treat them as layout
   failures.

**Minimum set and uniqueness.**

10. Each candidate needs six usable images in total, its hero included, with at least
    three candidate-exclusive images. Count only images that meet step 5. Do not reuse
    one candidate's exclusive image in the other candidate.
11. If the usable set cannot reach six images, stop with `IMAGE_SET_INCOMPLETE`. Do
    not build a candidate with missing or unverified photos, and do not substitute
    template demo imagery.

**Ledger.** Record for each image: candidate slot, section, exact image URL, its
individual photo-page URL, source type (`business_source`, `pexels`, or `unsplash`),
creator, rights basis, and discovery method. Keep the ledger in the
`IMAGE-ASSET-LEDGER` comment the validator reads. The validator checks the photo-page
URL for each stock image, so it must come from search or fetch results.
