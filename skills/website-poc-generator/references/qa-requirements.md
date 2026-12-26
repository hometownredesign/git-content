# ChatGPT-native QA requirements

## Required distributed photographic imagery (release gate)

Each of the two candidate HTML files (Forty and Story) must contain at least **six distinct, meaningful photographic assets**: one unique hero and at least five supporting photographs placed across relevant content sections. At least **three of the six assets per candidate must be candidate-exclusive**, including its hero; the two candidates must have different heroes. Prefer fully distinct six-image sets. Repeating a URL, using alternate crops or renditions of one source, or adding logos, icons, SVG marks, gradients, textures, placeholders, emoji, or empty image containers does not satisfy the count. Images must be business- and section-relevant. Each candidate fails this gate if it has fewer than six qualifying photographs or does not meet the uniqueness requirements.

The worker must inventory actual HTML image sources and CSS backgrounds, deduplicate canonical URLs, and record URL/source, hero or supporting-section placement, section identity, alt treatment, and evidence level. Run the checked-in `website-poc-generator/validate_candidates.py` against both final candidate files together; its six-image and candidate-set checks are mandatory before publication. Browser checks, when available, must verify that the hero and supporting images load, have nonzero dimensions, and are visible on desktop and mobile. If the runtime cannot inspect pixels or load remote assets, report that limitation honestly; do not claim a visual/load pass. The independent post-nonce evidence validator's existing three-image/two-supporting-section check is a lower bound only and does not replace the six-image policy or the local candidate validator. A missing or unverifiable six-image set is a delivery blocker, not a reason to silently replace photographs with CSS decoration.

This document defines the complete QA scope for this skill. Run only the exact-byte static checks and in-session Python/Chromium checks below. Do not invoke repository workflow scripts, the official 27-check suite, an external image reviewer, or a separate service. No external result is needed for a successful native QA pass.

## Required quality-dimension review

In addition to the executable checks below, assess all three quality
dimensions for each candidate. They are independent quality assessments, not
delivery gates. A failed, blocked, or unverified dimension must be reported
honestly and results in `native_qa_status: PARTIAL` when delivery safety
passes. Record a `quality_dimensions` object for each candidate in
`native-qa.json`, with `functional`, `visual`, and `experience`
entries. Each dimension entry contains `status`, concise candidate-specific
`evidence`, and an `indicators` object. Use these functional indicator keys:
`navigation_and_links`, `ctas_and_interactions`,
`responsive_accessibility`, and `forms_and_submission_behavior`. Use the
visual rubric keys: `hierarchy_and_scanability`,
`typography_and_spacing`, `color_and_contrast`,
`composition_and_finish`, and
`visual_relevance_and_template_identity`. Use the experience rubric keys:
`orientation_and_next_steps`, `content_flow`,
`affordance_and_feedback`, `responsive_continuity`, and
`motion_and_interaction_restraint`. Every indicator records a status and a
concise finding; include evidence paths when available. Each dimension should have a concise status and supporting
evidence. A dimension that needs work or cannot be assessed is not a PASS;
record it and retain an overall PARTIAL rather than blocking candidate
delivery.

- **Functional quality:** Confirm that navigation, links, CTAs, responsive
  behavior, accessible controls, and represented interactions work as
  intended. Confirm that there are no inert or misleading controls, broken
  destinations, or unsupported form/submission behavior. The static and
  browser checks below provide supporting evidence; do not substitute a
  source-code-only assertion for a behavior check when the browser can test it.
- **Visual quality:** Apply every indicator in the [visual-quality rubric](design-system.md#visual-quality): hierarchy/scanability, typography/spacing, color/contrast, composition/finish, and visual relevance/template identity. Record a concrete observation for each (for example, where the primary message and CTA appear, whether spacing/type are consistent, and whether any section is clipped or visually disconnected). PASS requires all indicators to be satisfied. FAIL examples include a buried primary message, inconsistent type/spacing, low-contrast actions, accidental gaps/clipping, unrelated imagery, or both candidates with effectively identical structure. If image pixels are unavailable, assess the visible layout and CSS treatment, and assess image relevance only from defensible source provenance, category mapping, and section context. Lack of pixel access alone does not fail visual quality when that evidence supports the asset choice. Keep image-content, crop, and pixel-level judgments UNVERIFIED; never claim visual inspection or approval. A knowingly unrelated asset or unsupported claim remains a failure.
- **Template palette identity:** Confirm that Forty is visibly light/green-led and Story is visibly dark/charcoal-led. Measure the proportion of non-photographic page area (excluding hero photography and image pixels) using the assigned background family; require at least 70%. A token-only check is insufficient. Record the percentage and evidence at desktop and mobile. A mismatch fails visual quality and must be recorded under both `color_and_contrast` and `visual_relevance_and_template_identity`; do not downgrade it to a minor deviation.
- **Experience quality:** Apply every indicator in the [experience-quality rubric](design-system.md#experience-quality): orientation/next steps, content flow, affordance/feedback, responsive continuity, and motion/interaction restraint. Record an observable example for each. PASS examples include an obvious route to contact, a logical progression from offer to supporting details, controls whose appearance and behavior agree, and a mobile layout that preserves essential actions. FAIL examples include buried contact paths, abrupt or duplicated content, inert or ambiguous controls, hidden key content, cramped mobile interactions, or distracting motion. A calm/static page can pass when its journey is complete; animation, scroll effects, video, and WebGL are optional and do not earn credit by themselves.

These rubric indicators define quality, not a fixed visual style or implementation recipe. Review each dimension independently for both candidates. Record concise indicator-level observations. Repair only delivery-safety defects or obvious, inexpensive issues; unresolved quality findings remain in the report and result in PARTIAL.

## Exact-byte static checks

Run against each final saved HTML file and retain its byte count and SHA-256:

- Complete HTML5 document with doctype, `html`, `head`, `body`, closing tags, language, nonempty title, viewport metadata, exactly one `main`, exactly one nonempty `h1`, and a nonempty embedded stylesheet.
- No required external stylesheet, script, build step, sibling asset, or unresolved local file reference. IDs are unique and same-page fragments resolve.
- Required Forty or Story template structure is present. All nine root palette tokens must exactly match the assigned template palette. The rendered page must also satisfy the mandatory palette-identity check: Forty is predominantly light/green; Story is predominantly dark/charcoal. A dark/navy Forty canvas or predominantly light Story canvas is a palette-identity failure, not a minor token deviation. Record the rendered non-photographic area measurement and contrast evidence. No visible template demo copy remains.
- HTML5 UP/template and CC BY 3.0 credit is present in source comments in the HTML document and embedded stylesheet, but absent from visible page text/UI. Do not use a visible attribution footer.
- All buttons have an accessible name. Every form field has a label or accessible name. Collapsed mobile navigation uses an accessible real button, accurate `aria-expanded` state, and working open/close behavior. Do not require a particular hamburger DOM structure.
- Contact-form behavior follows captured source evidence. If the source form is `PRESENT` and its field schema is captured, preserve its identifiable non-upload fields and use a clearly disclosed non-submitting demo Send control. If form presence is `PRESENT` but the schema remains `UNVERIFIED` after the bounded alternate-source attempt, preserve all identifiable fields; do not invent unidentified controls. If none are identifiable, omit the form and inquiry fields, use verified contact actions, and record the source-fidelity limitation and lack of full form parity. This documented limitation alone does not fail native QA; the candidate must still pass every executable check and must not claim form parity. If `ABSENT`, keep the candidate form-free. If presence is `UNVERIFIED`, follow the source-research safe fallback: do not add a form or inquiry fields, use only verified contact actions, and record the source-form status as `UNVERIFIED`. A candidate that adds an unsupported form or contradicts an identified source field fails this check.
- No candidate offers file upload: reject file inputs, upload/attachment labels or controls, drop zones, and file-picker UI. Record each omitted source upload as `POLICY_NO_FILE_UPLOAD` with source position and evidence.
- Every Wix production image URL is canonicalized to the observed original `/media/<asset-id>` URL. Preserve the discovered transformed URL and source location in evidence. Do not embed image bytes.

A failed static check is a quality finding unless it violates the delivery-safety gate: truthful source-grounded content, safe core contact actions, no unsafe forms/file uploads, or standalone HTML document integrity. Never mark an unchecked condition as PASS. The worker may publish PARTIAL when those four delivery-safety checks pass even if other static checks fail or remain unverified.

The QA harness is part of the runtime and must be validated before its
results are used. Follow the harness-construction, smoke-test, bounded-cell,
error-isolation, and recovery requirements in
[the runtime capability matrix](chatgpt-runtime-capability-matrix.md).
A harness exception is neither a candidate pass nor a candidate failure;
preserve completed results, identify affected checks, and rerun them only
after correcting and smoke-testing the harness. This document defines the
required QA checks and result interpretation, not a second implementation
manual for the Python/JavaScript harness.

An `asyncio.CancelledError` or notebook-level cancellation means the QA matrix was interrupted. Record it as incomplete, not as a candidate pass/failure. Close browser resources in `finally`, do not present partial outputs as complete evidence, and resume only with a bounded clean rerun after addressing the interruption cause.

## In-session Chromium checks

Preflight Chromium once, then run the full browser check set on the exact final HTML bytes at **1440×900** and **390×844**. Also render at **768×900** for the contact/form fit measurements below, near a common layout breakpoint. Use `page.set_content()` when supported and do not wait for network idle.

At desktop and mobile viewports, measure and record:

- Hero, main, and required section geometry; viewport-edge hero width; and horizontal overflow.
- Hero coverage and composition. Record geometry and any uncovered bands or awkward cropping. The 2 CSS pixel edge tolerance is a precision quality target, not a candidate-delivery gate. A CSS/color hero treatment is valid when no suitable photo is available.
- Visibility and placement of the H1 and primary CTA; the CTA must fit in the first viewport.
- Computed text/background contrast for visible CTAs, including the header/navigation **Contact** link. Record contrast below 4.5:1 or unmeasurable contrast as a visual-quality finding. Preserve basic readability and a usable core contact action; do not block delivery solely on a contrast measurement.
- Header navigation counts and link limit; mobile menu initial hidden state, open/close by click, Enter and Space, Escape close, focus return, and visible focus indicator.
- CTA arrow absence, form non-submission behavior, and console/runtime errors relevant to the candidate.
- Contact layout at all three widths: measure the contact container, form, labels, and controls; confirm no horizontal clipping, overlap, or unexpected narrow columns. If a two-column form grid is active, each input must be at least 160 CSS pixels wide; otherwise the form fields must stack. Do not allow nested section/container padding to collapse the form's usable width. Record the form and field-grid dimensions in evidence.

Capture a desktop and mobile viewport PNG per candidate when supported, plus a focused contact-section screenshot at desktop and mobile sizes whenever the source has a contact form. These screenshots are local QA artifacts only: record browser/version, viewport size, local screenshot path, and candidate digest; inspect the contact screenshots for cramped controls, doubled gutters, clipped labels, and awkward stacking. The worker must never upload screenshots or include them in its publication set. If the session cannot expose saved PNG pixels, say screenshot pixel inspection was unavailable; geometry and interaction measurements may still pass independently.

## Remote images and screenshots

Remote Wix image retrieval and image-pixel inspection are not required QA checks in this runtime. Do not retry the known Wix limitation on every run, and do not treat missing remote image loads as candidate layout failures. If Chromium reports image elements incomplete, record `remote_images: UNAVAILABLE_KNOWN_RUNTIME_LIMIT` and classify the screenshots `layout_only_missing_remote_images`. Do not claim image relevance, crop, alt accuracy, decoded dimensions, resolution, or reuse terms were visually approved. Keep `image_content_status: UNVERIFIED`; it does not block `native_qa_status`.

Source-research uncertainty is reported separately from native rendering and interaction QA. An unverified source form must trigger the form-free safe fallback above; record the source-fidelity limitation in `evidence/index.md`. It is not itself a native QA failure. Native QA still fails if the candidate invents a form, inquiry field, contact detail, or submission behavior.

Use image URLs and observed alt text only as source-grounded placement hints. Do not invent substitute assets, embed image bytes, or create an external review request unless the user specifically asks for one.

## Pass rule and repair loop

`native_qa_status: PASS` requires every required static and executable browser check above to pass for both exact final HTML digests. Use `PARTIAL` whenever the delivery-safety checks pass but any other static, browser, visual, or experience check fails, is blocked, or remains unverified. Browser preflight failure is therefore a PARTIAL outcome, not a reason to withhold the candidates or nonce. If a check fails, repair only delivery-safety defects or obvious, inexpensive issues; recompute the digest and rerun checks affected by changed bytes. Do not repeat identical repairs or claim results for superseded bytes.
