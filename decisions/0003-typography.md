# 0003 Typography and font hosting

- **Status:** Accepted
- **Date:** 2026-12-09
- **Decision issue:** [#8](https://github.com/Pick-Your-AI/pick-your-ai-brand-kit/issues/8), part of the [decisions epic #2](https://github.com/Pick-Your-AI/pick-your-ai-brand-kit/issues/2)
- **Decided:** at the organization owner's request (CompleteDotTech) in the [brand kit program](https://github.com/Pick-Your-AI/pick-your-ai-brand-kit/issues/1); drafted by Claude. Supersede through a new Decision issue.

## Context

| Project | Fonts today |
| --- | --- |
| Website | Space Grotesk (display), DM Sans (body), IBM Plex Mono (labels, ids, figures). All SIL OFL 1.1, self-hosted subsets in `public/fonts/`, metric-matched fallbacks tested in CI. Its Content-Security-Policy is `font-src 'self'` and its privacy notice promises no third-party requests on page load. |
| Leaderboard | System fonts only; web fonts deferred until a licence check, a self-hosted subset and a layout-shift check exist. |
| Meeting pages (`internal-discussion`) | Google Fonts links. |
| `.github` banners and repo cards | `system-ui` in SVG; Segoe UI in the card renderer. |

The website has already done the licence check, the subsetting and the layout-shift work the leaderboard was waiting for.

## Options

1. Keep the website's three families and make self-hosting mandatory.
2. Use system fonts everywhere (no files to host, but no typographic identity, and the wordmark could not be set in type).
3. Keep the families but allow third-party font services.

## Decision

**Option 1.**

### Families and roles

| Role | Family | Weights | Use |
| --- | --- | --- | --- |
| Display | **Space Grotesk** | 400–700 (variable) | Headings, the wordmark, large figures |
| Body | **DM Sans** | 400–700 (variable) | Running text, controls, navigation |
| Mono | **IBM Plex Mono** | 400 and 600 | Labels, eyebrows, ids, code, figures in tables |

All three are under the SIL Open Font License 1.1, which allows self-hosting, bundling in apps and redistribution with the licence kept.

### Hosting

- **Self-host, always.** Projects serve the font files from their own origin or bundle them. No requests to Google Fonts, Adobe Fonts, Bunny Fonts or font CDNs. That keeps CSPs at `font-src 'self'` and page loads free of third-party requests.
- The kit ships the upstream Latin files with their full weight ranges and licences in `fonts/`, plus `fonts/fonts.css` with `@font-face` rules. Projects may subset further for size (the website does), as long as the licence and copyright name records are kept.
- `font-display: swap` for Space Grotesk and DM Sans, `optional` for IBM Plex Mono, as the website measured: a late mono swap re-lays every numeric column.
- Each family ships with a metric-matched fallback face (`'<Family> Fallback'`, local Arial/Helvetica/Liberation Sans or Courier New/Liberation Mono with `size-adjust` and ascent/descent overrides, values measured by the website's tests), so swapping in the web font does not shift the layout.

### System fonts

System fonts are allowed only as the tail of the stacks in the tokens (`system-ui, sans-serif` and `ui-monospace, monospace`) and where a web font cannot be loaded at all: email, PDFs that cannot embed fonts, and native app chrome that follows platform conventions. Native apps that show the wordmark use the logo files, not type.

### Type scale

One scale for every project, in the tokens as `--font-size-*`:

| Token | Size | Typical use |
| --- | --- | --- |
| `2xs` | 10 px | Uppercase mono eyebrows and badges |
| `xs` | 11 px | Micro labels |
| `sm` | 12 px | Secondary text, table meta |
| `md` | 13 px | Navigation, dense tables |
| `base` | 14 px | Interface body text |
| `lg` | 16 px | Reading body text (articles, docs) |
| `xl` | 18 px | Lead paragraphs |
| `2xl` | 21 px | Wordmark in headers, small headings |
| `3xl` | 24 px | Section headings |
| `4xl` | 30 px | Page headings |
| `5xl` | 40 px | Large page headings |
| `6xl` | 55 px | Hero headings |

Line height 1.15 for display headings, 1.6 for body text. Letter spacing −0.03 em for display type and the wordmark, 0.06 em for uppercase mono badges, 0.15 em for uppercase mono eyebrows.

### Numerals

Use `font-variant-numeric: tabular-nums` wherever figures line up (tables, prices, counts) and IBM Plex Mono for ids and figures that are read character by character.

## Consequences

- **Website:** no change; its fonts and fallbacks are the kit's. Its `DESIGN_SYSTEM.md` line saying fonts load from Google Fonts is wrong and gets fixed ([#394](https://github.com/Pick-Your-AI/pick-your-ai-website/issues/394)).
- **Leaderboard:** may load the brand fonts now; the licence, subsetting and layout-shift questions in [#576](https://github.com/Pick-Your-AI/pick-your-ai-leaderboard/issues/576) are answered by this record and the kit's fallback faces.
- **Meeting pages:** drop the Google Fonts links and use the kit's files ([internal-discussion#62](https://github.com/Pick-Your-AI/internal-discussion/issues/62)).
- `brand-check` flags font families outside this list and any request to a third-party font service ([0005](0005-enforcement.md)).
