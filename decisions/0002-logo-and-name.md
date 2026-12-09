# 0002 Logo, wordmark and name

- **Status:** Accepted
- **Date:** 2026-12-09
- **Decision issue:** [#7](https://github.com/Pick-Your-AI/pick-your-ai-brand-kit/issues/7), part of the [decisions epic #2](https://github.com/Pick-Your-AI/pick-your-ai-brand-kit/issues/2)
- **Decided:** at the organization owner's request (CompleteDotTech) in the [brand kit program](https://github.com/Pick-Your-AI/pick-your-ai-brand-kit/issues/1); drafted by Claude. Supersede through a new Decision issue.

## Context

Two marks and three spellings are in use:

| Item | Where | What it is |
| --- | --- | --- |
| Teal mark | `.github/assets/favicon.svg`, the website's `public/favicon.svg`, every `.github` banner | A white "P" stroke and an amber dot on a teal `#0f766e` rounded square, drawn on a 32-unit grid. The `.github` README says never to regenerate it with an image model. |
| Mint tile | The website header (`src/components/layout.tsx` `Brand`, `.brand-mark` in `mock.css`) and marketing PR #6 | A CSS square in the accent mint with a dark "P" typed in Space Grotesk and a small dark dot. Not a file. |
| **Pick Your AI** | `.github` `docs/NAMING.md` (approved 2026-10-29), org profile, banners | Product name in prose |
| PickYour.AI | Website `<title>`, Open Graph title, README heading | Mixed with the domain |
| PickYour**AI** | Website header wordmark | "AI" in mint, no spaces |

No trademark registration was found, and the licence of the logo was an open item in marketing PR #1.

## Decision

### The mark

- **The teal mark is the only logo.** Its geometry and colours stay exactly as they are: rounded square (corner radius 7 of 32) in brand teal `#0f766e`, white "P" stroke 3 units wide, amber `#fbbf24` dot of radius 2.5 at the lower right.
- `logo/favicon.svg` in the kit is byte-for-byte the existing `favicon.svg`, so the copies already in `.github` and on the website stay valid. Every other logo file is generated from the same geometry.
- **The mint tile is retired.** The website header shows the teal mark.
- The mark is never redrawn, traced, recoloured or regenerated with an image model. The single-colour versions (navy or white, with the "P" and the dot cut out) are the only other colourings.

### The name

- In prose, titles and metadata the product is **Pick Your AI**: three words, capitalised as shown, no hyphen, no dot. This includes HTML `<title>`, Open Graph titles, README headings and alt text.
- `Pick-Your-AI` is only the GitHub organization. `pickyour.ai` (lowercase) is only the domain and is written as a link or a domain, not as a name.
- "PickYour.AI", "PickYourAI", "Pick-Your-AI" (as a name) and abbreviations such as "PYA" are retired.
- Formal titles follow `Pick Your AI — <Thing>` (the pattern already used for GitHub Project titles).

### The wordmark

- The wordmark spells the name exactly: **Pick Your AI**, in Space Grotesk Bold (700), letter spacing −0.03 em.
- "Pick Your" takes the text colour and "AI" takes the accent colour of the background it sits on: `#eaf2f3` and mint `#69e5bd` on dark, `#12302e` and green `#13775e` on light.
- In logo files the letters are outlined, so they never depend on an installed font. On web pages, a header may set the wordmark as live text with the same font, weight, spacing and colours, next to the mark file; that keeps it readable by screen readers and translatable.

### Lockups

| Lockup | Use | Construction |
| --- | --- | --- |
| Horizontal (default) | Headers, banners, documents | Mark on the left; wordmark cap height centred on the mark; wordmark size 0.62 × mark height; gap 0.32 × mark height |
| Stacked | Square spaces: avatars with room for text, posters, slides | Mark centred above the wordmark |
| Mark alone | Favicons, app icons, avatars, small spaces | The 32-unit tile |

Each lockup is provided for light and dark backgrounds and in single-colour navy and white.

### Clear space and size

- **Clear space:** a quarter of the mark's height on every side (8 units of the 32-unit tile), for the mark and for both lockups. Nothing else (text, edges, other logos) enters it.
- **Minimum size:** mark 16 px only as a browser favicon, 24 px everywhere else; horizontal lockup 24 px mark height; stacked lockup 64 px total height. In print: mark 6 mm, horizontal lockup 6 mm mark height.

### Misuse

Do not: recolour the tile, the "P" or the dot; change the corner radius or proportions; stretch or rotate; add shadows, outlines, gradients or glows; place the full-colour mark on busy photos or on teal (use the single-colour white version); set the wordmark in another font or with spaces removed; put the logo inside a sentence instead of the name; combine the logo with another organization's logo without owner approval.

### Licence and trademark wording

- The kit's MIT licence covers its code, documentation and design tokens. **The name, the mark and the lockups are excluded** from it.
- Anyone may use the name and the unmodified logo files to refer to Pick Your AI accurately (articles, links, "listed on" badges), provided the use does not suggest endorsement or partnership and the logo is not made part of another product's name or logo.
- Do not use ™ or ® until the owners decide on a registration; ® needs an actual registration. Have counsel review this wording before any filing.
- Fonts keep their own licence (SIL Open Font License 1.1, see [0003](0003-typography.md)).

## Consequences

- **Website** ([#394](https://github.com/Pick-Your-AI/pick-your-ai-website/issues/394)): the header shows the teal mark and the live-text wordmark "Pick Your AI"; `<title>`, Open Graph title, README and on-page copy say "Pick Your AI". The favicon stays.
- **`.github`** ([#54](https://github.com/Pick-Your-AI/.github/issues/54)): `favicon.svg` already matches. Banners set "Pick Your AI" in system UI type; they move to the kit's outlined lockup when regenerated.
- **Marketing** ([#15](https://github.com/Pick-Your-AI/pick-your-ai-marketing/issues/15)): PR #6's end card uses the retired mint tile and "PickYourAI"; it should use the kit's horizontal lockup.
- **Internal discussion** ([#62](https://github.com/Pick-Your-AI/internal-discussion/issues/62)): meeting pages use the kit's lockup instead of a hand-built wordmark.
- `brand-check` flags logo-like files that do not match the kit's checksums ([0005](0005-enforcement.md)).
