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
overrides below. The methods in this section were tested in the sandbox; results
are in section 8.13.

**Discovery of source-site images.**

1. Read the business's source pages with `web_fetch`. Only URLs that appeared in an
   earlier search or fetch result can be fetched.
2. Record every `<img>` URL found in the page markdown as a source image, with its
   page URL and alt text. This route misses `srcset`, lazy-load, Open Graph, and
   CSS background images. Record the limitation in the evidence:
   `discovery: web_fetch-markdown-img-only`.
3. Exclude logos, icons, social badges, award graphics, and tracking pixels. Do not
   use them as photographs.

**Finding stock photos (Pexels and Unsplash).**

4. Discover candidates with listing pages first. For each subject the business
   needs, fetch one Unsplash subject listing page with `web_fetch`, using the
   hyphenated subject as the path (`https://unsplash.com/s/photos/<subject>`, for
   example `snow-shovel-driveway` or `tree-trimming`). One listing fetch returned
   about fifteen free photos with photographer names, photo-page URLs and image
   URLs, so this replaces most one-search-per-photo work. Record each entry marked
   free (not Unsplash+) as a candidate only. Listing entries are not usable until
   step 5 passes. If a listing page is empty or returns only Unsplash+ entries, run
   one targeted `web_search` for that subject (for example
   `unsplash photo snow shovel driveway`) and fall back to the photo-page check.
   Subjects that have produced usable results are tree care and snow removal.
   Subjects that have not are aeration, fertilizer, and hedge trimming (see section
   8.13). Plan for more subjects than the minimum, so one dead subject does not stop
   the run.
5. A stock image is usable only when all of these hold, each shown by search or fetch
   results. Every listing candidate must have its own photo page fetched before use:
   - its own individual photo page (`unsplash.com/photos/<slug>-<id>` or
     `pexels.com/photo/<id>/` for that image alone);
   - its exact image URL (`images.unsplash.com/...` or `images.pexels.com/...`);
   - a licence that is free to use, shown on that photo page (for Unsplash, the
     `Free to use under the Unsplash License` line).
   Grouped, collection, search, category, and article pages never count, even if
   they display the image. Never build an image URL by pattern, and never pair an image URL
   with a page that does not show it. A listing page's image URL counts only when
   the photo's own page confirms it.
6. **Unsplash+ is excluded.** Reject any Unsplash photo whose page says
   `Licensed under the Unsplash+ License`, shows a plus-sign or lock icon, or is
   credited to a paid collection contributor such as Getty Images. Only the free
   Unsplash License qualifies.
7. Record the creator's name from the photo page (`meta-author`, the `by ...` line,
   or the `@handle`). If the photo page was not fetched, record
   `creator: not credited on source page`. Never guess a creator or licence.

**Retrieving a photo page's image URL.** Fetching an Unsplash photo page with
`web_fetch` returns its image URL in the page content (`meta-og:image`,
`meta-twitter:image`, and the image element). Use that URL only for the photo that
page describes. Unsplash fetches may return a stored copy with an older retrieval
date; record the `retrieved_at` value.

**Fixed fallback pools are not used.** `fallback-image-pools.json` states that it
applies "no licensing verification." Step 5 requires a verified free licence on each
photo page, so pool URLs cannot satisfy it. Do not use them in this runtime.

**Other public-domain sources are not used.** Public-domain government photos (for
example CDC/PHIL) are outside the Pexels and Unsplash sourcing this skill defines.
Do not use them unless this section is amended.

**Hotlinking.**

8. Candidates reference each image by its absolute URL. Do not embed image bytes,
   and do not download images into the run directory.
9. Production pages therefore load their photos from third-party hosts. This is
   the same approach the ChatGPT worker takes, and it is an approved exception to
   standalone output for image URLs only. Scripts, stylesheets, and fonts remain
   self-contained.
10. Browser checks may report images as not loaded in the sandbox. Record them as
    `remote_images: UNAVAILABLE_SANDBOX_NETWORK` and do not treat them as layout
    failures.
    A placeholder-image stub may be used to check layout offline. It is not image
    verification and does not replace step 5.

**Minimum set and uniqueness.**

11. Each candidate needs six usable images in total, its hero included, with at least
    three candidate-exclusive images. Count only images that meet step 5 and are not
    Unsplash+. Do not reuse one candidate's exclusive image in the other candidate.
    The remaining images may be shared only when they are exceptionally relevant to
    both candidates. The minimum for both candidates is nine distinct photos; twelve
    are preferred.
12. If the usable set cannot reach that minimum after listing discovery and targeted
    searches, stop with `IMAGE_SET_INCOMPLETE`. Do
    not build a candidate with missing or unverified photos, and do not substitute
    template demo imagery or fallback pool URLs.

**Ledger.** Record for each image: candidate slot, section, exact image URL, its
individual photo-page URL, source type (`business_source`, `pexels`, or `unsplash`),
creator, licence line as shown on the page, retrieval date, and discovery method.
Keep the ledger in the `IMAGE-ASSET-LEDGER` comment the validator reads. The
validator checks the photo-page URL for each stock image, so it must come from
search or fetch results.

**8.13 What has been tested (2026-12-28).**

- **Verified usable (six, all free Unsplash License, each with its own page, image
  URL and photographer):**

  | Photo page ID | Photographer | Subject | Retrieval note |
  |---|---|---|---|
  | `bsld7GjQwjI` | Michael Smith | Man mowing lawn | live fetch, 2026-12-11 |
  | `iFaH7ZPcbyM` | Erik Mclean | Ride-on mower on grass | stored copy, 2026-12-15 |
  | `zRCNMoW-goc` | Jeremy Boley | Mower on dry field | stored copy, 2026-11-09 |
  | `hrppkmnDjs` | Nellie Adamyan | Person shovelling snow | stored copy, 2026-12-06 |
  | `PKDwV90qna8` | Zack Masters | Arborist climbing ladder | stored copy, 2026-12-02 |
  | `C-g9MSA8dZ8` | Zack Masters | Arborist rappelling | stored copy, 2026-12-02 |

- **Yield by subject.** Tree care and snow removal produced free photo pages.
  Lawn mowing produced them too, mostly through the Pexels and Unsplash results
  already logged. Aeration, fertilizer spreading and hedge trimming produced none:
  their results were editorial articles, Unsplash+ items, or paid stock listings.
- **Rejected sources.** Unsplash+ photos (including a snow-removal series and a
  tree-care series credited to Getty Images), Pexels photo pages (blocked to
  `web_fetch` by bot detection), article pages, collection pages, the fixed fallback
  pools, and public-domain CDC photos.
- **Yield per search.** About one free photo page per targeted search. Most
  searches returned none.
- **Sandbox limits.** The sandbox cannot reach the customer's site or the image
  hosts, so the Claude build cannot download, embed, or visually check the images.
- **Customer site.** The Naturescape Indianapolis South page has no usable business
  photos. It shows only an award badge and a social logo, both excluded by step 3.
- **Current status.** Six of the nine distinct photos needed for the minimum. Three
  more are needed, from subjects not yet covered, such as mowing or landscaping
  variety, and the run stops with `IMAGE_SET_INCOMPLETE` until they are found.
