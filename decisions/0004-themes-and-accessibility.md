# 0004 Themes and accessibility floor

- **Status:** Accepted
- **Date:** 2026-12-09
- **Decision issue:** [#9](https://github.com/Pick-Your-AI/pick-your-ai-brand-kit/issues/9), part of the [decisions epic #2](https://github.com/Pick-Your-AI/pick-your-ai-brand-kit/issues/2)
- **Decided:** at the organization owner's request (CompleteDotTech) in the [brand kit program](https://github.com/Pick-Your-AI/pick-your-ai-brand-kit/issues/1); drafted by Claude. Supersede through a new Decision issue.

## Context

| Project | Themes today | Default |
| --- | --- | --- |
| Website | Light and dark, axe checks on every route in both | Dark unless the visitor picked light (`public/theme-init.js`) |
| Leaderboard | Light and dark, a unit test checks every text pair for AA | The system preference, overridable with `data-theme` |
| Voice builder | Light and dark | The stored choice, else the system preference (`app/theme-init.js`) |

The website and leaderboard already target WCAG 2.2 AA and never show status with colour alone.

## Decision

### Themes

- **Every interactive product interface ships a light and a dark theme**, built from the same semantic tokens, and meets the floor below in both. Static documents meant for printing (meeting pages, PDFs, press sheets) may ship the light theme only.
- **Default: the visitor's system setting** (`prefers-color-scheme`). A visible theme control lets the visitor choose; their choice is stored and wins over the system setting. The kit's `tokens.css` does this by default and honours `class="light"`/`class="dark"` on `<html>` or `data-theme="light|dark"` on any element.
- Where there is no system setting to read (social cards, video, slides, printed banners), dark is the default. README banners ship both through `<picture>` and `prefers-color-scheme`.

### Contrast floor: WCAG 2.2 AA, in both themes

| What | Minimum |
| --- | --- |
| Body text, links, labels, status words | 4.5:1 |
| Large text (24 px and up, or 18.66 px bold and up) | 3:1 |
| Form control boundaries, focus indicators, icons and graphics that carry meaning | 3:1 |

The kit's CI computes every text/background pair defined in `tokens.json` for both themes and fails if one falls below its floor (generated table in [`colours.md`](../colours.md)). Projects check the pairs they compose themselves; the website and leaderboard already do so in CI.

### Interaction

- **Focus:** a visible ring on every focusable element, `2px solid var(--color-focus)` with a 2 px offset (`--focus-ring`), at least 3:1 against what surrounds it. Never remove an outline without a replacement. In forced-colours mode the ring uses the system `Highlight` colour.
- **Target size:** at least 24 × 24 px (WCAG 2.5.8); 44 × 44 px for primary touch controls.
- **Motion:** honour `prefers-reduced-motion` (the kit's motion tokens drop to 0 ms); nothing that matters is conveyed only by animation; nothing flashes more than three times a second.
- **Never colour alone:** every status pairs an icon with a word: Pass ✓, Fail ✕, Unknown !, Skipped ·. "Unknown" is never styled like "pass" (website `docs/DESIGN_SYSTEM.md`, status semantics).

## Consequences

- **Website:** both themes already pass. Its default changes from "dark unless chosen" to "the system setting unless chosen" ([#394](https://github.com/Pick-Your-AI/pick-your-ai-website/issues/394)); tests that need a theme already set it explicitly.
- **Leaderboard and voice builder:** already follow the system setting; their contrast checks move onto the kit's token values.
- **Meeting pages:** light only, from the tokens.
- The kit's own CI enforces the floor on every token pair ([0005](0005-enforcement.md)).
