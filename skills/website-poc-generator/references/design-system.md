## Required quality dimensions

Every candidate must meet all three dimensions below. They are equally
required; a strong result in one dimension does not compensate for a weak
result in another. Evaluate the finished experience in the context of the
business, its source material, audience, and chosen template.

### Functional quality

The site must be usable and dependable: navigation, links, CTAs, responsive
behavior, accessible controls, and any represented interactions must work as
intended. Forms must follow the source-evidence and no-submission rules. Do
not include inert controls, misleading affordances, broken destinations, or
behavior that depends on unavailable services.

### Visual quality

Evaluate the rendered page using the observable rubric below. Each indicator
must be satisfied; a strong result elsewhere does not offset a visible
defect.

- **Hierarchy and scanability:** The business identity, primary message, and
  primary action are immediately distinguishable. Heading levels and section
  emphasis guide the eye in a logical order. PASS: the hero communicates who
  the business serves and what to do next. FAIL: several elements compete
  equally, the main message is buried, or headings look like unrelated styles.
- **Typography and spacing:** Type sizes, weights, line lengths, and spacing
  form a consistent system; text is readable without crowding or arbitrary
  gaps. PASS: related sections share spacing logic and body copy is
  comfortably readable. FAIL: inconsistent scales, cramped text, awkward
  line breaks, or large unexplained empty areas.
- **Color and contrast:** Colors have deliberate roles and text remains legible against its actual surface. Required CTA contrast checks must pass.
  PASS: accent colors consistently identify actions and supporting surfaces.
  FAIL: low-contrast text, random accent use, or controls that visually
  disappear into their backgrounds.
  Apply WCAG 2.2 AA to all text, not only CTAs: 4.5:1 for normal text and
  3:1 for qualifying large text (24 CSS px regular or 18.66 CSS px bold).
  Check small uppercase eyebrow/section labels, captions, metadata, links,
  navigation, and form text against their actual rendered backgrounds.
  Measure after opacity, overlays, gradients, image treatments, and state
  styling. For text over images or variable backgrounds, maintain the required
  ratio across the full text area or add a stable contrast overlay/surface.
  Do not use muted gold or other low-luminance accent shades for small text on
  dark green/dark surfaces; use a lighter accessible shade or light neutral,
  and reserve muted accents for non-text decoration. Preserve the palette's
  overall character while repairing failing foreground/background pairs.
  Record the role, colors, measured ratio, threshold, and repair for each
  failure. A visible text contrast failure prevents visual-quality PASS.
- **Composition and finish:** Sections have purposeful proportions and
  alignment, with coherent transitions between backgrounds, images, and
  content. PASS: sections feel composed as one site and key content aligns
  consistently. FAIL: accidental gaps, clipped/crowded elements, repetitive
  blocks without hierarchy, or visibly unfinished sections.
- **Visual relevance and template identity:** Imagery, when used, has a
  defensible relationship to the business and section based on available
  source provenance, category mapping, and surrounding context. When image
  pixels are actually observable, assess the depicted subject and crop too.
  If pixels are unavailable, do not claim visual inspection or mark image
  content approved; record that limitation separately as UNVERIFIED. Lack of
  pixel access alone does not fail this indicator when the asset's provenance
  and intended section fit are defensible. When suitable imagery is
  unavailable, CSS, color, and typography must form an intentional visual
  treatment. The two supported candidates retain recognizable template identities
  and meaningful structural/content differences. PASS: a considered six-image set with defensible provenance, a unique hero,
  and at least three candidate-exclusive images supports the brand. FAIL:
  knowingly unrelated imagery, a stretched thumbnail, unsupported claims
  about unseen pixels, missing image count/uniqueness, or two near-identical
  layouts; the two templates may intentionally share the same palette.

### Mandatory template palette identity

Treat the assigned Forty/Story palette as a template identity requirement, not merely a color suggestion. Forty must read as a light, green-led design: pale sage/off-white page canvas, white surfaces, forest-green accents, and dark readable typography. Story must read as a dark, charcoal-led design: charcoal page canvas and broad content bands, dark elevated surfaces, light typography, restrained grey/charcoal accents, and its required full-bleed photographic hero. Do not allow original scaffold defaults to override these directions. Forty retaining the original dark navy canvas or Story retaining a predominantly white canvas is a visual-identity failure.

Assess the rendered page, not only CSS variable declarations. Excluding photographic pixels and the photographic hero, at least 70% of the remaining page area must use the assigned light or dark background family. Record the measurement method, viewport(s), and observed percentage. A correct token table with incorrect rendered surfaces is not a pass. Palette identity failure prevents visual-quality PASS and must be recorded as a failed `color_and_contrast` and `visual_relevance_and_template_identity` finding; it is not waived as a minor token deviation. Delivery may remain PARTIAL only under the existing delivery-safety policy, with the failure explicitly recorded.

### Experience quality

Evaluate the complete journey, not the number of effects. Each indicator
must be satisfied in the context of the business and the chosen design.

- **Orientation and next steps:** Visitors can tell where they are, what the
  business offers, and how to take the next useful step. PASS: navigation,
  section labels, and primary CTA reinforce a clear path. FAIL: visitors must
  guess where key information or contact actions are.
- **Content flow:** Information appears in a useful order, with sections
  answering likely visitor questions and transitions that make the page
  coherent. PASS: service/value information leads naturally to proof or
  details and then contact. FAIL: abrupt topic jumps, duplicated content, or
  important information stranded in an unexpected place.
- **Affordance and feedback:** Interactive elements look actionable and
  communicate their state or result; controls do not imply unsupported
  behavior. PASS: a menu opens/closes accessibly and a CTA clearly navigates
  to its destination. FAIL: inert buttons, ambiguous click targets, or
  interactions with no understandable outcome.
- **Responsive continuity:** The same essential content and actions remain
  discoverable and comfortable across desktop, tablet, and mobile. PASS:
  navigation, reading order, and contact actions adapt without clipping or
  awkward stacking. FAIL: hidden key content, horizontal overflow, cramped
  controls, or mobile layouts that lose the page's intent.
- **Motion and interaction restraint:** Any motion or transition serves
  orientation, comprehension, feedback, or brand expression and remains
  unobtrusive. A calm/static page passes when its hierarchy and flow are
  complete. PASS: no motion is needed, or a subtle effect improves feedback
  without delaying access. FAIL: effects distract, obscure content, slow
  interaction, or exist only to decorate an otherwise unresolved layout.
  Motion must respect reduced-motion preferences and must not impair
  accessibility, performance, readability, or core usability.

Scroll reveals, animation, hover states, micro-interactions, video, and WebGL
are optional techniques, not acceptance criteria. Do not award a pass merely
for including them or fail a candidate for omitting them.

A candidate passes only when all three dimensions are independently reviewed
and meet the quality bar. Record concise, observable evidence for each
indicator and any repair made in the candidate's QA result. If an indicator
fails, repair it and reassess the affected dimension. Do not claim PASS when
a dimension was not meaningfully assessed.

### 5. Generate candidates
Create two distinct complete documents (Forty and Story) from the same verified source brief. Each must include:
- `<!doctype html>`, `<html>`, `<head>`, and `<body>`; useful title and meta description; semantic sections and logical heading hierarchy.
- Exactly one embedded `<style>` element; no external CSS or build dependencies. Inline, dependency-free JavaScript is permitted only for the accessible mobile navigation, a clearly disclosed non-submitting form demonstration, or small progressive-enhancement motion. Keep content and core navigation usable without JavaScript, honor reduced-motion preferences, and do not add external scripts, analytics, storage, or network submission behavior.
- A full-bleed, edge-to-edge photographic hero using that candidate's unique hero image from its six-image set. The hero image must not be used by another candidate in the same run. Prefer business-owned source imagery; use a relevant Pexels or Unsplash image when the source site does not provide a suitable hero. Use deliberate `cover` cropping and focal positioning, a readable contrast treatment, and a primary CTA visible in the first viewport on desktop and mobile. An observed source URL remains usable when the runtime cannot fetch it; report image-load status honestly. For Story, override the scaffold's `image-position-right` split-banner CSS: its unique hero photograph must cover the complete viewport-height banner, with headline, supporting copy, and primary CTA layered over the image. Do not put the image below a separate text-only hero or use an image-free color panel.
- The verified source logo when available, with sensible sizing and preserved proportions.
- Source-grounded copy, contact details, and form schema supported by the source brief. Record image validation limits as specified in the image policy; unavailable image pixels do not block native QA.
- Primary CTA labels and icons without arrow glyphs or arrow icons. Every visible CTA, including the header/navigation Contact CTA, must measure at least 4.5:1 text contrast against its rendered background at desktop and mobile.
- Responsive navigation. When navigation collapses on mobile, implement a working accessible hamburger/menu interaction (inline, dependency-free JavaScript is allowed for this interaction). Use a real button with an accessible name, `aria-controls`, and synchronized `aria-expanded`; start with the menu hidden/collapsed; support keyboard activation and touch; allow closing by the toggle and Escape; return focus appropriately; preserve visible focus; and ensure menu links work. Do not create inert controls. A no-script alternative is acceptable only if it provides equivalent discoverable open/close and keyboard behavior and passes the same browser checks.
- Responsive layout, accessible labels, visible keyboard focus, and reduced-motion support.
- Contact layout must have one horizontal content gutter per edge. Do not put a padded `.section-pad` contact section inside a template wrapper that already supplies horizontal padding. Let the contact copy/form columns and the form's field grid stack before their available widths become cramped. When a two-column field grid is used, each input must have at least 160 CSS pixels of rendered width; otherwise switch the field grid to one column. Keep labels and controls inside the form box without overlap or horizontal clipping.
- Meaningful layout and content differences that satisfy each template's defining structure—not merely different colors or typography.

Never include fictional contact information or a placeholder that could be mistaken for real information. Avoid adding interactive controls that do not work. Each candidate uses six meaningful photographs selected before layout generation, including its unique hero and five supporting images. At least three images per candidate, including the hero, must be exclusive to that candidate. Use Pexels/Unsplash to fill gaps when the business source has fewer than six suitable images; never satisfy the count with unrelated images or duplicate crops. If suitable assets cannot be obtained, report the exact image shortfall rather than describing an image-free design as image-complete.

### Image-led design requirements

Before choosing the layout, allocate at least six distinct, relevant photographs to each candidate using the image ledger defined in [image policy](image-policy.md). Use a candidate-specific hero photograph and distribute the remaining five or more images across meaningful sections. Each candidate must have at least three photographs that are exclusive to that candidate within the submitted set. Build the Forty and Story image assignments together so their hero imagery and exclusive assets are intentionally different.

Render ledger assets as real image elements with `data-image-id`; mark the hero image with `data-image-role="hero"`. The HTML image element must use the exact URL recorded in the ledger. Choose crop, focal point, aspect ratio, and section placement to fit the actual subject. Do not use a stock image as if it were a photograph of the business, its employees, customers, projects, or premises. A decorative background, logo, icon, gradient, texture, or duplicated crop does not satisfy the photographic count.

If a suitable image cannot be found, do not fill the gap with generic imagery or an image-free visual substitute and call the requirement complete. Preserve safe progress, identify the missing assets, and report the candidate image-set shortfall.
