# Colours

Every value below is read from a file and cited. Contrast ratios are **computed** here with the WCAG 2.x relative-luminance formula; they are not taken from the sources.

## 1. Brand mark colours

Read from `assets/favicon.svg` in [.github](https://github.com/Pick-Your-AI/.github/blob/main/assets/favicon.svg) (identical to the website's `public/favicon.svg`):

| Role          | Hex       | Where it appears |
| ------------- | --------- | ---------------- |
| Tile          | `#0f766e` | `<rect fill>`    |
| Mark stroke   | `#ffffff` | `<path stroke>`  |
| Signature dot | `#fbbf24` | `<circle fill>`  |

Other hex values present in the banner and divider SVGs (`assets/banner-dark.svg`, `banner-light.svg`, `divider.svg`): `#5eead4`, `#f0fdfa`, `#042f2e`, `#0f766e`, `#fbbf24`. Their roles inside the artwork were not verified.

## 2. Brand teal and amber scale

Source: [.github README "Assets" section](https://github.com/Pick-Your-AI/.github/blob/main/README.md), "Brand tokens". That text says the tokens match the application's `src/styles/index.css`; they were **not** found in that file when checked (see "Discrepancy" below), so treat this scale as sourced from the `.github` README only.

| Token                     | Hex       |
| ------------------------- | --------- |
| Teal 50                   | `#f0fdfa` |
| Teal 300                  | `#5eead4` |
| Teal 500                  | `#14b8a6` |
| Teal 600                  | `#0d9488` |
| Teal 700 (primary)        | `#0f766e` |
| Teal 800                  | `#115e59` |
| Teal 950                  | `#042f2e` |
| Amber 400 (signature dot) | `#fbbf24` |
| Amber 500                 | `#f59e0b` |
| Amber 600                 | `#d97706` |

Neutral slate-style colours used in the org's README badges: `#334155` and `#64748B` (shields.io badge colours in `.github` `profile/README.md` and the website README). A neutral scale is **not defined yet**.

## 3. Website UI theme tokens

Source: `pick-your-ai-website` [`src/styles/mock.css`](https://github.com/Pick-Your-AI/pick-your-ai-website/blob/main/src/styles/mock.css) (`:root` for dark, `html.light` for light) with the contrast-floor overrides in [`src/styles/index.css`](https://github.com/Pick-Your-AI/pick-your-ai-website/blob/main/src/styles/index.css) (`--dim`, `--on-accent`).

| Token                                  | Dark theme | Light theme                   |
| -------------------------------------- | ---------- | ----------------------------- |
| `--bg`                                 | `#080e16`  | `#f4f8f7`                     |
| `--bg2`                                | `#0d1420`  | `#f0f5f4`                     |
| `--surface`                            | `#101927`  | `#ffffff`                     |
| `--surface2`                           | `#15202f`  | `#eaf0ef`                     |
| `--surface3`                           | `#1a2939`  | `#e5eeed`                     |
| `--line`                               | `#263441`  | `#cad9d7`                     |
| `--line2`                              | `#334351`  | `#9ebbb4`                     |
| `--text`                               | `#eaf2f3`  | `#12302e`                     |
| `--muted`                              | `#91a5b3`  | `#52716e`                     |
| `--dim` (as overridden in `index.css`) | `#809ba8`  | `#55706c`                     |
| `--accent`                             | `#69e5bd`  | `#13775e`                     |
| `--accent2`                            | `#28b899`  | `#0e846a`                     |
| `--on-accent` (`index.css`)            | `#072b25`  | `#ffffff`                     |
| `--orange`                             | `#f3b76c`  | not overridden in light theme |
| `--red`                                | `#fb817c`  | not overridden in light theme |
| `--blue`                               | `#91b8fa`  | not overridden in light theme |

`index.html` also sets `<meta name="theme-color" content="#080e16">` and `<meta name="color-scheme" content="dark light">`.

## 4. Computed contrast pairs

Computed with WCAG 2.x relative luminance, ratio $(L_1 + 0.05)/(L_2 + 0.05)$. Normal text needs 4.5:1 (AA), large text and UI components 3:1. These are computed here, not measured on rendered pages, and not copied from the sources.

| Pair                                | Foreground | Background | Ratio (computed) | AA normal text | AA large text / UI |
| ----------------------------------- | ---------- | ---------- | ---------------- | -------------- | ------------------ |
| White on brand teal 700 (favicon)   | `#ffffff`  | `#0f766e`  | 5.47:1           | Pass           | Pass               |
| Amber 400 dot on teal 700 (favicon) | `#fbbf24`  | `#0f766e`  | 3.28:1           | Fail           | Pass               |
| Teal 800 on white                   | `#115e59`  | `#ffffff`  | 7.58:1           | Pass           | Pass               |
| Teal 50 on teal 950                 | `#f0fdfa`  | `#042f2e`  | 13.87:1          | Pass           | Pass               |
| Teal 300 on teal 950                | `#5eead4`  | `#042f2e`  | 9.78:1           | Pass           | Pass               |
| Amber 400 on teal 950               | `#fbbf24`  | `#042f2e`  | 8.67:1           | Pass           | Pass               |
| Amber 400 on white                  | `#fbbf24`  | `#ffffff`  | 1.67:1           | Fail           | Fail               |
| Amber 600 on white                  | `#d97706`  | `#ffffff`  | 3.19:1           | Fail           | Pass               |
| Dark theme: text on bg              | `#eaf2f3`  | `#080e16`  | 17.05:1          | Pass           | Pass               |
| Dark theme: muted on bg             | `#91a5b3`  | `#080e16`  | 7.59:1           | Pass           | Pass               |
| Dark theme: dim on bg               | `#809ba8`  | `#080e16`  | 6.61:1           | Pass           | Pass               |
| Dark theme: accent on bg            | `#69e5bd`  | `#080e16`  | 12.49:1          | Pass           | Pass               |
| Dark theme: on-accent on accent     | `#072b25`  | `#69e5bd`  | 9.80:1           | Pass           | Pass               |
| Light theme: text on bg             | `#12302e`  | `#f4f8f7`  | 13.18:1          | Pass           | Pass               |
| Light theme: muted on bg            | `#52716e`  | `#f4f8f7`  | 4.97:1           | Pass           | Pass               |
| Light theme: dim on bg              | `#55706c`  | `#f4f8f7`  | 5.00:1           | Pass           | Pass               |
| Light theme: accent on bg           | `#13775e`  | `#f4f8f7`  | 5.12:1           | Pass           | Pass               |
| Light theme: on-accent on accent    | `#ffffff`  | `#13775e`  | 5.49:1           | Pass           | Pass               |

Consequences (derived from the computed ratios): do not set small text in amber on white or on teal 700; use amber as a decorative accent or on teal 950. The website itself aims for WCAG 2.2 AA (`pick-your-ai-website` README).

## Discrepancy to resolve

The brand teal scale (section 2) and the website's UI theme (section 3) are different palettes: the app's accent is mint `#69e5bd` / green `#13775e`, while the logo and org assets use teal `#0f766e`. Which is the master brand palette is **to define** (owner decision). Also, the `.github` README says the tokens come from the app's `src/styles/index.css`, but the theme tokens are in `src/styles/mock.css`.
