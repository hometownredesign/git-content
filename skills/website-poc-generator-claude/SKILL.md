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
- `website-poc-generator/assets/html5up/` (the Forty and Story template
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

- Candidate 1 is Forty and Candidate 2 is Story only. Never create or accept any other candidate number.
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

## 8. Images

This section applies after the lock is taken, during candidate generation. It
follows `source-research.md` and `image-policy.md`, with the overrides below.
Photos from the business's own pages come first. Stock photos are a fallback, used
only when the business's pages do not supply enough usable images.

**A. Extract the business's own images.**

1. Fetch the business's homepage with `web_fetch`. Ask for the image sources rather
   than a page summary: every `<img>` src, every `srcset` entry, `data-src` and
   other lazy-load attributes, Open Graph and Twitter image tags, and CSS
   `background-image` URLs. For each, record the absolute URL, the alt text and the
   nearest heading.
2. Collect the internal links from the navigation, footer and buttons. Fetch each
   same-site page with the same request, up to the page limit in the candidate plan.
   Only URLs that appeared in an earlier search or fetch result may be fetched.
3. Include any contact, booking or gallery page found in step 2.
4. Classify each image. Exclude logos, icons, social badges, award or service-area
   badges, and tracking pixels. Do not use them as photographs.
5. De-duplicate by the source file's identity (its file name or ID), not by its
   resized URL. Count each distinct photograph once.
6. Record each distinct photo as `business_source` with its page URL, its exact image
   URL as returned, its alt text, its nearest heading, and
   `discovery: web_fetch-summary`. Because the fetch result is a summary written by a
   model, the list may be incomplete. Record that limitation in the evidence.
7. Pick the largest usable business photo for the hero. A resized copy that the
   page offers only in small sizes is recorded as `resolution: small` and cannot be
   the hero.
8. Business photos still need the rights review in section C: confirm the page
   belongs to the business, and flag any image showing identifiable people,
   licence plates, street addresses or third-party branding.

**B. Fill the gap with stock photos (fallback only).**

9. Use stock only when the reviewed business photos cannot supply the minimum in
   section C. Use the free-licence stock library named in `source-research.md`.
10. Search by subject with one fetch of the library's subject listing page, using the
    hyphenated subject as the path. A listing returns many entries with photographer
    names and URLs. Record each free-licence entry as a candidate only. Plan for more
    subjects than the minimum, so one weak subject does not stop the run.
11. If a listing is empty or shows only paid-tier entries, run one targeted search for
    that subject and check the results the same way.
12. A stock photo is usable only when its own photo page is fetched and shows all of:
    the free-licence line, the creator's name, and an image URL that matches the one
    the listing or page returned. Grouped, collection, search, category and article
    pages never count. Paid-tier items are rejected.
13. Never build an image URL by pattern.

**C. Rules that apply to all images.**

14. Each candidate needs six usable images in total, its hero included, with at least
    three candidate-exclusive images. Count only images that pass section A step 8 or
    section B step 12. Do not reuse one candidate's exclusive image in the other
    candidate. Shared images are allowed only when they are exceptionally relevant to
    both. The six-image minimum applies independently to both candidates. Twelve are
    preferred. Both candidates need distinct heroes.
15. Candidates reference each image by its absolute URL. Do not embed image bytes or
    download images into the run directory.
16. Browser checks may report images as not loaded in the sandbox. Record them as
    `remote_images: UNAVAILABLE_SANDBOX_NETWORK` and do not treat them as layout
    failures. A placeholder-image stub may check layout offline. It is not image
    verification and does not replace the checks above.
17. If the usable set cannot reach the minimum after section A and section B, stop
    with `IMAGE_SET_INCOMPLETE`. Do not build a candidate with missing or unverified
    photos, and do not substitute template demo imagery or the fixed fallback pools.
18. Public-domain government photos and other sources are not used unless this
    section is amended.

**Ledger.** Record for each image: candidate slot, section, exact image URL, its
photo-page URL (for business photos, the page where it was found), source type
(`business_source`, or the stock source type that the evidence schema defines),
creator, licence line as shown on the page (or `not applicable` for business
photos), retrieval date, discovery method and any resolution or rights flag. Keep
the ledger in the `IMAGE-ASSET-LEDGER` comment the validator reads. The validator
checks the photo-page URL for each stock image, so it must come from search or fetch
results.

## 9. Candidate build and QA checklist

This section was added after two candidates were shipped without a header menu and
with a broken in-page link. Every item below must be checked and recorded in
`native-qa.json` before a candidate is committed. A check that was not run is
recorded as `NOT_RUN`, never as a pass.

**A. Layout signatures.** Build from the template's own layout selectors, as
`template-specifications.md` requires.

1. **Forty:** a full-screen hero (height equal to the viewport), a two-column tile
   grid of at least three tiles (`.tiles`), a separate story section, and a contact
   band.
2. **Story:** a full-bleed photographic hero filling the viewport, followed by
   spotlight sections (`banner`, `spotlight`), a gallery (`gallery`, `items`), and
   a contact section.
3. A candidate built without these signatures is not a candidate. Stop with
   `LAYOUT_SIGNATURE_MISSING` rather than submitting it.

**B. Navigation (mandatory on both candidates).**

4. **Header menu.** A header with the business name, no more than five links
   including the Contact call-to-action, and a visible Contact call-to-action. The
   nav must appear on the page; a page with no `<nav>` element fails this check.
5. **Mobile menu.** At widths of 760 px and below, the menu collapses behind an
   accessible toggle button. The button has `aria-expanded`, and the menu starts
   hidden. Test each of these in the browser:
   - click opens and closes the menu;
   - Escape closes it and returns focus to the toggle;
   - focus is visible on the toggle and links.
6. **Link targets.** Every `href="#x"` on the page has a matching `id="x"`. Run this
   check on the final HTML, not on the template. Any unmatched target fails.

**C. Palette and contrast.**

7. The rendered tokens match the slot's table in `template-specifications.md`
   exactly. No template default colour from the source remains as a page surface.
8. Measure the text contrast of every visible call-to-action, including the header
   Contact link. Each must reach 4.5:1 or it fails.

**D. Automated checks (run every time, in this order).**

9. Run `validate_candidates.py` on the pair and save its full output. Its findings go
   into `native-qa.json` as-is.
10. Render each candidate at 1440×900, 768×900 and 390×844. Record horizontal
    overflow (must be 0), hero height against the viewport, the mobile menu test
    from B5, the link-target check from B6, and any page or console errors.
11. Record `remote_images: UNAVAILABLE_SANDBOX_NETWORK` for photos that do not load.
    Do not treat those as layout failures.

**E. Failure handling.**

12. A failure in B, C or the layout signatures is repaired in the candidate and the
    whole checklist is run again. A repaired candidate is not reported as passing
    until the rerun is recorded.
13. If a failure remains after two repair passes, deliver the candidate only as
    PARTIAL, and only if every delivery-safety check passes. List each remaining
    failure in `native-qa.json`. If delivery-safety fails, stop with
    `CANDIDATE_QA_FAILED`.
14. A validator finding is never hidden or removed to make a check pass. The
    template's `overflow-x: hidden` finding stays in `native-qa.json` until the owner
    decides how to handle the shared template CSS.

**F. Pre-delivery review.** Before the candidate is committed, the rendered
screenshots are checked by eye for the header menu, the hero, the palette and the
section order. Anything missing is recorded as a failure under section E.
