# 0001 Palette

- **Status:** Accepted
- **Date:** 2026-12-09
- **Decision issue:** [#6](https://github.com/Pick-Your-AI/pick-your-ai-brand-kit/issues/6), part of the [decisions epic #2](https://github.com/Pick-Your-AI/pick-your-ai-brand-kit/issues/2)
- **Decided:** at the organization owner's request (CompleteDotTech) in the [brand kit program](https://github.com/Pick-Your-AI/pick-your-ai-brand-kit/issues/1); drafted by Claude. Program owners can supersede it through a new Decision issue (see [README](README.md)).

## Context

Pick Your AI shows two looks today ([.github#53](https://github.com/Pick-Your-AI/.github/issues/53)):

| Where | Look | Origin |
| --- | --- | --- |
| `.github/assets` (logo, banners, hero images, repo cards, tier icons) | Teal `#0f766e` scale, pale `#f0fdfa`, one amber `#fbbf24` dot | Generated 2026-10-16 (`assets/PROMPTS.md`) |
| `pick-your-ai-leaderboard` `apps/web/src/styles/tokens.css` | Teal `#0f766e`, slate greys, amber accent | Copied on purpose from an older website revision (`c731bc4`) |
| `pick-your-ai-website` `src/styles/mock.css` | Navy `#080e16`, mint `#69e5bd` / `#28b899`, light and dark themes | The approved design mock (`docs/design/pickyourai-complete.html`) |
| `pick-your-ai-voice-builder` `app/index.html` | Warm greys `#0d0d0f`, green `#5fc49a`, warm orange "lit" accent | Its own |

Facts that weigh on the choice (contrast ratios computed with the WCAG 2.x formula by `scripts/kitlib.py`):

- The website is the public face at pickyour.ai and the only project with a finished design system: two themes, axe checks on every route in CI, and a documented contrast floor (`docs/DESIGN_SYSTEM.md`).
- The teal mark is already everywhere: it is the favicon of the website and the logo in every `.github` banner. White on teal is 5.47:1, and the teal tile stands out against both page backgrounds (3.54:1 on navy `#080e16`, 5.11:1 on `#f4f8f7`).
- The leaderboard's teal is a copy of a look the website has since left, not a separate brand.
- Amber fails as text on light backgrounds (`#fbbf24` on `#f4f8f7` is 1.56:1), so it can only be an accent there.

## Options

1. **Teal and amber everywhere.** Keeps the logo and the generated art. Re-skins the website away from its approved, tested design and redoes its light and dark contrast work.
2. **Navy and mint everywhere.** Keeps the website. The logo would be recoloured, and every generated `.github` image (heroes, banners, 6 repo cards, 7 tier icons) regenerated.
3. **Merge.** Navy and mint for every interface; the teal "P" mark and amber dot stay as the logo and colour the illustrations.

## Decision

**Option 3, with each colour given one job.**

1. **Interface colours.** Every product interface, in both themes, uses the semantic tokens in [`tokens/tokens.json`](../tokens/tokens.json). They are the website's approved values, including the contrast fixes it made in `src/styles/index.css`:

   | Role | Dark | Light |
   | --- | --- | --- |
   | Page background | `#080e16` | `#f4f8f7` |
   | Card surface | `#101927` | `#ffffff` |
   | Text | `#eaf2f3` | `#12302e` |
   | Muted text | `#91a5b3` | `#52716e` |
   | Accent (links, primary buttons, focus) | mint `#69e5bd` | green `#13775e` |
   | Text on accent | `#072b25` | `#ffffff` |

2. **Brand colours.** **Brand teal `#0f766e`** is the logo tile and the main colour of illustrations, with the teal scale (`#f0fdfa` to `#042f2e`) for illustration shading. **Signature amber `#fbbf24`** is the logo dot and, in an illustration, exactly one small accent. Brand teal is not an interface accent; the interface accent is mint on dark and green on light.
3. **Status colours.** Pass is green, fail is red, unknown is amber/orange, skipped is grey, and synthetic or preview data is violet. Severity uses red (error), orange (warning) and blue (info). Each status has text, border and background values for both themes, taken from the website's badges.
4. **Amber stays reserved.** In an interface the amber/orange family means "unknown" or "warning", and nothing else: never decoration, never highlight, never pass. Outside interfaces it is the logo dot and the one accent in an illustration.
5. **Violet is reserved for synthetic data and preview notices** (the website's demo banner and "synthetic" badge). It is never decorative and never appears in illustrations.
6. **Neutrals.** The website's blue-greys (dark theme) and grey-greens (light theme) are the neutrals. Slate (`#0f172a` to `#f8fafc`) is retired.
7. **One palette.** The palette group in `tokens.json` (about 70 colours) is the complete list of colours Pick Your AI uses. It is also the list `brand-check` accepts as colour literals ([0005](0005-enforcement.md)).

One deliberate adjustment to the website's values: in the light theme, dim text uses the muted grey `#52716e` instead of `#55706c`. On light surfaces the AA floor puts the two at the same lightness (difference ΔE 1.2, not visible), so the kit keeps one value.

## Consequences

- **Website:** no visible colour change. Its custom properties map onto the kit's tokens ([website#394](https://github.com/Pick-Your-AI/pick-your-ai-website/issues/394)). The favicon and OG card already match (teal mark, teal illustration).
- **Leaderboard:** moves from teal and slate to the navy and mint tokens. Its amber accent and amber dark-theme focus ring become mint ([leaderboard#576](https://github.com/Pick-Your-AI/pick-your-ai-leaderboard/issues/576)).
- **Voice builder:** moves from warm greys to the navy and mint tokens ([voice-builder#19](https://github.com/Pick-Your-AI/pick-your-ai-voice-builder/issues/19)).
- **`.github` art:** illustrations, banners and repo cards already use brand teal with one amber accent. Nothing has to be regenerated for this decision ([.github#54](https://github.com/Pick-Your-AI/.github/issues/54) can still align backgrounds later).
- **Marketing:** PR #6's animation already uses the website colours; its logo follows [0002](0002-logo-and-name.md).
- Every pair of text and background colours in the tokens is checked against the floor in [0004](0004-themes-and-accessibility.md) on every pull request; the generated table is in [`colours.md`](../colours.md).
