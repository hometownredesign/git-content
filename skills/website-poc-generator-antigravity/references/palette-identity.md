# Mandatory Template Palette Identity & Contrast Requirements

Binding mirror of the canonical specification in
`skills/website-poc-generator/references/template-specifications.md`
(commit `df8a7ef0b3736c966096b05c76bf921959e8e2b5`, 2026-12-28) and the QA gate
in `skills/website-poc-generator/references/design-system.md`
(commit `a796e7a569fabf3dd1c028b2147ac1307c9ee862`).

If this file ever conflicts with the canonical `skills/website-poc-generator/`
reference at the pinned commit, the **canonical** reference wins.

## 1. Exact `:root` CSS Custom Properties

Define all nine tokens verbatim in `:root` and use them where their semantic
roles apply. Do **not** invent ad hoc palettes for the business, and do **not**
leave template scaffold backgrounds (such as Forty's original navy `#242943`)
as page-level surfaces.

| Token | Forty · slot 1 — `light/green` | Story · slot 3 — `light/charcoal` |
| --- | --- | --- |
| `--ink` | `#202b29` | `#242628` |
| `--ink-soft` | `#52615c` | `#5d6062` |
| `--paper` | `#f4f6f1` | `#f3f4f3` |
| `--surface` | `#ffffff` | `#ffffff` |
| `--accent` | `#285144` | `#45484b` |
| `--accent-dark` | `#1a352d` | `#252729` |
| `--accent-soft` | `#adc0a7` | `#d6d8d8` |
| `--accent-warm` | `#795f25` | `#86543f` |
| `--line` | `#d3ddd4` | `#d3d5d5` |

> **Historical note:** Commit `337ef4e24734aa3d2648bf2f4941df6dc22251a6`
> (2026-12-26) temporarily changed Story to `dark/charcoal`. Commit
> `df8a7ef0b3736c966096b05c76bf921959e8e2b5` (2026-12-28) superseded it and
> restored Story to the approved **`light/charcoal`** specification above.

## 2. Mandatory Rendered-Area Palette Identity (≥ 70% Light)

Palette identity is mandatory, not an optional stylistic preference:

- **Forty (`light/green`):** Predominantly pale sage/off-white (`--paper: #f4f6f1`)
  or white (`--surface: #ffffff`) canvas and broad content bands, with
  forest-green accents (`--accent: #285144`, `--accent-dark: #1a352d`), sage
  highlights (`--accent-soft: #adc0a7`), warm accent (`--accent-warm: #795f25`),
  and dark readable text (`--ink: #202b29`). Do **not** turn most of the page
  into dark green or dark charcoal panels.
- **Story (`light/charcoal`):** Predominantly soft neutral grey/off-white
  (`--paper: #f3f4f3`) or white (`--surface: #ffffff`) canvas and broad content
  bands, with charcoal text (`--ink: #242628`), restrained charcoal accents
  (`--accent: #45484b`, `--accent-dark: #252729`), soft grey
  (`--accent-soft: #d6d8d8`), and warm terracotta details
  (`--accent-warm: #86543f`). Do **not** render Story as a predominantly dark
  page.
- **Coverage threshold:** Excluding photographic pixels and the photographic
  hero, at least **70%** of non-photographic rendered page area must use the
  assigned **light** background family on both Forty and Story.

## 3. WCAG Contrast Verification (≥ 4.5:1 Normal Text)

Measure actual rendered text/background pairs (normal text ≥ `4.5:1`;
qualifying large text ≥ `3.0:1`). At minimum verify all six pairings for each
candidate:

1. `--ink` on `--paper`
2. `--ink` on `--accent-soft`
3. `--ink-soft` on `--paper`
4. `#ffffff` on `--accent`
5. `#ffffff` on `--accent-dark`
6. `#ffffff` on `--accent-warm`

Also test any additional text/background pairing introduced by section or
surface variants. Record token values, usage, rendered-area identity
measurement, contrast ratios, and pass/fail result in candidate evidence.
Repair usage/foreground treatment without altering the assigned token values.
