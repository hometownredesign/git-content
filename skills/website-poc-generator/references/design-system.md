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

The site must look intentionally art-directed and professionally finished.
Require a clear visual hierarchy, deliberate typography and spacing, coherent
color use, strong section composition, readable contrast, and compelling
visuals. Use relevant source imagery when suitable; when it is unavailable,
create an equally intentional CSS, color, or typographic treatment rather
than inserting unrelated or weak imagery. The three candidates must retain
their distinct template identities and have meaningful layout/content
differences—not merely different colors.

### Experience quality

The complete journey must feel considered, engaging, and appropriate to the
business. Require clear content flow, useful feedback and affordances,
cohesive transitions, and purposeful interaction or motion where they improve
comprehension, orientation, or delight. Select techniques to suit the brand
and content: scroll reveals, animation, hover states, micro-interactions,
video, and WebGL are possible tools, not universal checklist items. A
deliberately calm or static experience can pass when that is the strongest
choice and the page still feels polished and engaging; omitting effects by
default or leaving the experience flat, awkward, or unfinished does not pass.
All motion must respect reduced-motion preferences and must not impair
accessibility, performance, readability, or core usability.

A candidate passes only when all three dimensions are independently reviewed
and meet the quality bar. Record concise evidence and any repair made for
each dimension in the candidate's QA result. Do not claim PASS when a
dimension was not meaningfully assessed.

### 5. Generate candidates
Create three distinct complete documents from the same verified source brief. Each must include:
- `<!doctype html>`, `<html>`, `<head>`, and `<body>`; useful title and meta description; semantic sections and logical heading hierarchy.
- Exactly one embedded `<style>` element; no external CSS or build dependencies. Inline, dependency-free JavaScript is permitted only for the accessible mobile navigation, a clearly disclosed non-submitting form demonstration, or small progressive-enhancement motion. Keep content and core navigation usable without JavaScript, honor reduced-motion preferences, and do not add external scripts, analytics, storage, or network submission behavior.
- A full-bleed hero, edge-to-edge across the viewport. Prefer an observed source-image URL or approved category fallback when a suitable image exists; if none exists, use an intentional CSS/color/typographic treatment instead. Do not use a small or unrelated photo merely to satisfy a photo requirement. For a photo, use deliberate `cover` cropping and focal positioning, a readable contrast treatment, and a primary CTA visible in the first viewport on desktop and mobile. An observed source URL or category fallback remains usable when the runtime cannot fetch it; image load status is not a generation or native-QA gate. For Landed, its `#banner` must fill the entire hero rectangle at both viewports whether its visual treatment is photographic or CSS-based. Do not use a split-column hero.
- The verified source logo when available, with sensible sizing and preserved proportions.
- Source-grounded copy, contact details, and form schema supported by the source brief. Record image validation limits as specified in the image policy; unavailable image pixels do not block native QA.
- Primary CTA labels and icons without arrow glyphs or arrow icons. Every visible CTA, including the header/navigation Contact CTA, must measure at least 4.5:1 text contrast against its rendered background at desktop and mobile.
- Responsive navigation. When navigation collapses on mobile, implement a working accessible hamburger/menu interaction (inline, dependency-free JavaScript is allowed for this interaction). Use a real button with an accessible name, `aria-controls`, and synchronized `aria-expanded`; start with the menu hidden/collapsed; support keyboard activation and touch; allow closing by the toggle and Escape; return focus appropriately; preserve visible focus; and ensure menu links work. Do not create inert controls. A no-script alternative is acceptable only if it provides equivalent discoverable open/close and keyboard behavior and passes the same browser checks.
- Responsive layout, accessible labels, visible keyboard focus, and reduced-motion support.
- Contact layout must have one horizontal content gutter per edge. Do not put a padded `.section-pad` contact section inside a template wrapper that already supplies horizontal padding. For Landed, keep the `#five.wrapper.style2.special.fade` signature and make it the contact band; place the contact content directly inside it or remove the duplicate child gutters. Let the contact copy/form columns and the form's field grid stack before their available widths become cramped. When a two-column field grid is used, each input must have at least 160 CSS pixels of rendered width; otherwise switch the field grid to one column. Keep labels and controls inside the form box without overlap or horizontal clipping.
- Meaningful layout and content differences that satisfy each template's defining structure—not merely different colors or typography.

Never include fictional contact information or a placeholder that could be mistaken for real information. Avoid adding interactive controls that do not work. Photography is preferred but optional: when no suitable source or approved fallback exists, use deliberate CSS/color/typographic treatments for the hero and visual panels. Do not use a small or unrelated image just to satisfy an image requirement, and do not make image availability a reason to stop generation or publication.
