### 4. Select the real HTML5 UP scaffold, layout signature, and palette

Use the complete HTML5 UP packages bundled with this skill and the workflow's scaffold-selection implementation as the source of truth. Do not recreate the templates from memory or use a generic interpretation of their names. The bundle contains the full official template downloads, including HTML pages, CSS, scripts, fonts, images, and license/readme files; the workflow's `index.html`, `assets/css/main.css`, `LICENSE.txt`, and `README.txt` are preserved in the corresponding skill folders. These reference assets make template inspection self-contained; generated deliverables must still meet the standalone-output requirements below.

**Reference sources**

- Complete template packages: `assets/html5up/forty/` and `assets/html5up/story/`. Read the selected package's `index.html`, `assets/css/main.css`, `LICENSE.txt`, and `README.txt`; inspect its matching `assets/` resources when needed. The bundled four canonical files match the workflow source bundle at the time this skill package was synchronized. `assets/html5up/SOURCE.md` records bundle provenance and synchronization details.
- Fixed fallback URLs and category mappings: `references/fallback-image-pools.json`; do not reconstruct these from memory.
- When GitHub integration exposes `hometownredesign/git-content`, normally on ref `chatgpt-worker`, use it to compare the current `.github/workflows/chatgpt-website.yml`, `chatgpt_automation/scripts/template_scaffolds.py`, `palette.py`, `prepare_candidate_context.py`, `fetch_source_facts.py`, `website_chunks.py`, `site_quality.py`, `browser_qa.py`, repair scripts, `package_website_poc.py`, and `skills/website-poc-generator/evidence.schema.json`. Record the actual ref/commit. GitHub source access is for reading and comparison; it does not execute these scripts. Do not claim a script ran merely because its source was read. The slot signatures and palette table below are the self-contained fallback when repo access is unavailable.
- The official reference/demo/license URLs in the workflow manifest are: Forty `https://html5up.net/forty` and Story `https://html5up.net/story`; demos are under `https://html5up.net/uploads/demos/<slug>/`, and the license reference is `https://html5up.net/license`.
- The bundled template demo imagery and scripts are reference materials. Do not carry demo filler text, demo images, or template JavaScript into a generated business page unless its content and use are independently appropriate and validated. Generated pages must follow this skill's dependency and interaction limits.

**Candidate-to-template assignment and selection**

Create exactly two candidates: Candidate 1 / slot 1 = Forty and Candidate 2 / slot 2 = Story. Reject any upstream design plan that requests another candidate or unsupported template. Record each selected slot, template name/slug, official reference URL, demo URL, signature ID, and palette in the design/evidence report.

**Exact source-backed layout signatures**

Use these signatures as minimum structural and rendered-layout requirements. Preserve the recognizable component geometry and section rhythm while replacing demo copy, images, and branding with source-grounded business content.

1. **Forty — slot 1; signature ID `forty-image-tiles`.**
   - Source marker tags: `id="banner" class="major"`, `id="one" class="tiles"`, an `<article>` tile, `id="contact"`, and `id="footer"`.
   - Source sequence: `<header id="header">` → `<section id="banner" class="major">` → `<main id="main"><section id="one" class="tiles"><article>…</article></section>` → `<section id="two">` → `<section id="contact">` → `<footer id="footer">`.
   - Preserve a two-column desktop grid of at least three article tiles, with copy overlaid on their visual regions; use the `.tiles`, `.tiles article`, `.tiles article header`, and `.tiles article .image` patterns. Use source or approved fallback photos when suitable images are available; otherwise make the visual regions intentional CSS/color panels without fake image elements. Follow the tile grid with a separate text/story section and a contact band. The shared hero must remain full-screen, but may use a CSS/color treatment when no suitable photo is available; it does not replace the tile-grid signature.
   - Source CSS selectors used by the scaffold: `.tiles`, `.tiles article`, `.tiles article header`, `.tiles article .image`.


3. **Story — slot 2; signature ID `story-fullbleed-divided-panels-gallery`.**
   - Source marker tags: `id="wrapper" class="divided"`, a `banner style1 orient-left content-align-left image-position-right fullscreen`, a `spotlight style1 orient-right`, a `gallery style2 medium`, and an `items style1 medium` component.
   - Source sequence: `<div id="wrapper" class="divided">` → full-screen `.banner.style1` → alternating `.spotlight.style1.orient-right` / `.spotlight.style1.orient-left` panels → centered `.gallery.style2.medium` and/or `.items.style1.medium` module → contact.
   - Preserve the divided editorial rhythm: at least two broad alternating visual/copy spotlight panels, then a separate gallery or compact items band and contact. Keep `.banner`, `.spotlight`, `.orient-left/.orient-right`, `.gallery` or `.items`, and `.divided`. **Story's hero is always a full-bleed photographic hero**, using its own unique, relevant hero image from that candidate's six-image set. The hero must fill the viewport edge-to-edge and top-to-bottom on desktop and mobile; render the image as an absolutely positioned or equivalent full-coverage media layer with `object-fit: cover` (or equivalent), deliberate focal positioning, and a readable contrast treatment. Layer the headline, supporting copy, and primary CTA over the image. Override the source scaffold's `image-position-right` split-banner behavior; do not place a separate text panel beside the image, put the image below a text-only hero, or substitute an image-free CSS/color hero. If the initially selected image cannot support a safe crop, choose another suitable image under the existing image policy rather than abandoning the photographic hero. Keep the editorial spotlights, gallery/items, and contact sequence below the hero.
   - Source CSS selectors used by the scaffold: `.banner.style1`, `.spotlight.style1`, `.gallery.style2`, `.items.style1`.

**Exact slot palettes**

Apply the palette assigned to the candidate slot, not a palette chosen ad hoc for the business. Define these nine CSS custom properties in `:root` and use them throughout the page:

| Token | Forty · slot 1 — light/green | Story · slot 2 — light/charcoal |
|---|---|---|
| `--ink` | `#202b29` | `#242628` |
| `--ink-soft` | `#52615c` | `#5d6062` |
| `--paper` | `#f4f6f1` | `#f3f4f3` |
| `--surface` | `#ffffff` | `#ffffff` |
| `--accent` | `#285144` | `#45484b` |
| `--accent-dark` | `#1a352d` | `#252729` |
| `--accent-soft` | `#adc0a7` | `#d6d8d8` |
| `--accent-warm` | `#795f25` | `#86543f` |
| `--line` | `#d3ddd4` | `#d3d5d5` |

Normalize recognized template color-variable aliases to these tokens rather than allowing the original template's color names to bypass the assigned palette. The workflow's `palette.py` aliases include text/foreground → `ink`; muted/text-muted → `ink-soft`; background/bg → `paper`; cream → `surface`; olive/forest/brand/primary → `accent`; olive-dark/forest-dark/brand-dark/primary-dark → `accent-dark`; sage/sand/tint → `accent-soft`; copper/rust/brass → `accent-warm`; and border → `line` (including the corresponding `color-*` aliases defined in that script). Apply aliases according to each candidate's assigned palette; do not let the original Forty navy background (`#242943`) or Story's original white/light scaffold backgrounds survive as page-level surfaces.

**Palette identity is mandatory, not an optional stylistic preference.** Forty is the light/green design: the page canvas and broad content bands must be predominantly pale sage/off-white (`--paper`) or white (`--surface`), with forest-green accents and dark readable text. Green may be used for buttons, navigation, selected bands, borders, and emphasis; do not turn most of the page into dark green/charcoal panels. Story is the light/charcoal editorial design: the page canvas and broad content bands must be predominantly soft neutral grey/off-white (`--paper`) or white (`--surface`), with charcoal text, restrained charcoal accents, and warm terracotta details. Do not render Story as a predominantly dark page. Its photographic hero remains full-bleed, with an overlay that preserves readable text appropriate to the selected image and overlay treatment. Across each rendered page, at least 70% of non-photographic page area (excluding the photographic hero and image pixels) must use the assigned light background family. Small accent bands and controls do not redefine the overall page identity.

Verify that all nine root token values exactly match the assigned table and that each token is used where its semantic role applies. Measure actual rendered text/background pairs: normal text ≥4.5:1 and qualifying large text ≥3:1. At minimum measure `ink` on `paper`, `ink` on `accent-soft`, `ink-soft` on `paper`, white on `accent`, white on `accent-dark`, and white on `accent-warm`; also measure every additional text pair introduced by section/surface variants. If a nominal pair is not used for text, record N/A and the actual replacement pair tested. Record token values, usage, rendered-area identity measurement, contrast ratios, and result in evidence. Repair palette usage/foreground treatment without changing assigned values. Do not claim validation unless calculations and rendered-area review were performed.

**Attribution and license handling**

The bundled HTML5 UP templates carry the Creative Commons Attribution 3.0 Unported license. Read and preserve the selected template's bundled `LICENSE.txt`; retain the original copyright/license notices and include a reasonable attribution with the template name, HTML5 UP as the template source/author attribution where supplied by the source, the official template URL, the license name and URL (`https://creativecommons.org/licenses/by/3.0/`), and a clear statement that the template has been modified. Keep attribution comments in both the HTML and CSS portions of the generated source (for this standalone format, use an HTML comment in the document, preferably in `<head>`, and a CSS comment inside the embedded `<style>`). These credits are source comments only: do not render them as a footer, page text, or other visible UI. Do not imply HTML5 UP endorses the business or generated site. Include or link the license with the delivered file when practical, and do not remove notices from the bundled source. If source attribution details differ in a bundled file, follow that file and its license rather than inventing an author or title.

**Reference integrity and blocked state**

Before generation, confirm that the selected bundled template directory contains `index.html`, `assets/css/main.css`, and `LICENSE.txt`; confirm that all configured source markers exist in the HTML; confirm that at least two configured CSS selector rules can be extracted; and confirm that the license file contains the expected Creative Commons Attribution 3.0 notice. Use the actual source opening tags and CSS excerpts from that directory to guide the candidate. If GitHub access is available, compare these canonical files with the workflow bundle and note any mismatch; do not silently replace a bundled file with a remote copy. If a required reference is unavailable or fails these checks, report the exact path/marker/selector that failed and mark template parity BLOCKED. Do not invent a scaffold excerpt or call an “inspired” design compliant.
