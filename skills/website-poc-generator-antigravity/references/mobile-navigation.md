# Mandatory Mobile Navigation Menu Requirement

Both Forty and Story candidates must include a working, accessible,
palette-matched mobile navigation menu. Static wrapped header links or
nav-less topbars do **not** satisfy mobile usability QA.

## 1. Structural & Accessibility Requirements

- **Sticky header** with the business brand on the left and a dedicated toggle
  button on the right on mobile viewports (`<= 900px` for Forty, `<= 860px` for
  Story).
- **Accessible toggle button:** `<button type="button" class="menu-toggle">`
  with:
  - `aria-expanded="false"` by default (updated to `"true"` when open)
  - `aria-controls="<nav-id>"` pointing to the `<nav>` element's `id`
  - descriptive `aria-label` (e.g. `"Toggle navigation menu"`)
  - **Icon-only visible control:** the button must display the three-line hamburger glyph and no visible words (no “Menu,” “Explore,” or other text). Preserve the accessible name with `aria-label`; update it to “Open navigation” / “Close navigation” as the state changes.
  - minimum tap target height of `44px`
  - visible focus outline (`:focus-visible`)
- **Primary `<nav>` links:** Every anchor link must point to a real section
  `id` present on the page (no broken `#` anchors), with at least `44px` tap
  target height in the expanded mobile drawer. Include the primary phone CTA
  (`tel:`) when a phone number is verified.
- **Zero-dependency JS behavior:**
  - Clicking the toggle opens/closes the menu and updates `aria-expanded`.
  - Clicking any link inside the open mobile menu closes it.
  - Pressing `Escape` closes an open menu and returns focus to the toggle button.
  - Resizing past the mobile breakpoint resets the open state cleanly.
- **Palette compliance:** Style the header, toggle button, open drawer, borders,
  and hover/focus states exclusively with the candidate's canonical `:root`
  tokens from `references/palette-identity.md` (Forty `light/green`, Story
  `light/charcoal`).

## 2. Required Browser QA Verification

At both desktop (`1440×900`) and mobile (`390×844`), verify via Playwright or
Selenium:

1. **Desktop:** `.menu-toggle` is hidden (`display: none`), `<nav>` is visible
   inline, zero horizontal overflow (`scrollWidth <= innerWidth`).
2. **Mobile closed:** `.menu-toggle` is visible (`height >= 44px`),
   `aria-expanded === "false"`, `<nav>` is collapsed (`display: none`), zero
   horizontal overflow.
3. **Mobile open:** Click `.menu-toggle`; verify `aria-expanded === "true"`,
   `<nav>` is visible, every link has height `>= 44px`, and zero horizontal
   overflow occurs while open.
4. **Mobile Escape close:** Send `Escape`; verify `aria-expanded === "false"`
   and `<nav>` returns to `display: none`.
5. **Console:** Zero non-network severe console errors.
