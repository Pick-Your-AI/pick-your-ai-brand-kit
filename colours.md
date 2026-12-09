# Colours

Decided in [0001 Palette](decisions/0001-palette.md). The values below are generated from [`tokens/tokens.json`](tokens/tokens.json); do not edit the tables by hand (run `python scripts/build_tokens.py`).

## The short version

- **Interfaces** use the semantic `--color-*` tokens from [`tokens/tokens.css`](tokens/tokens.css): navy and mint in the dark theme, grey-green and green in the light theme.
- **The logo** is brand teal `#0f766e` with the amber `#fbbf24` dot. Teal and amber also colour illustrations ([imagery.md](imagery.md)).
- **Status** has its own colours: green pass, red fail, amber/orange unknown, grey skipped, violet synthetic data. Always with an icon and a word.
- **Nothing else.** If a colour is not in the palette below, do not use it. Need a tint? Mix a token: `color-mix(in oklab, var(--color-accent) 16%, transparent)`.

## Brand colours

| Colour | Hex | Job |
| --- | --- | --- |
| Brand teal | `#0f766e` | The logo tile, in both themes. The main colour of illustrations (with the teal scale for shading). Not an interface accent. |
| Signature amber | `#fbbf24` | The logo dot. In an illustration, exactly one small accent. In an interface, the amber/orange family means "unknown" or "warning" only. |

White on brand teal is 5.47:1. The amber dot on the tile is 3.28:1, enough for a graphic but not for text.

## Interface colours

Use the semantic token, not the hex value, so both themes work. The token switches with the theme.

<!-- BEGIN GENERATED: semantic (scripts/build_tokens.py) -->
| Token | Dark | Light | Use |
| --- | --- | --- | --- |
| `--color-bg` | `#080e16` | `#f4f8f7` | Page background |
| `--color-bg-subtle` | `#0d1420` | `#f0f5f4` | Alternate page band |
| `--color-surface` | `#101927` | `#ffffff` | Cards and panels |
| `--color-surface-2` | `#15202f` | `#eaf0ef` | Element on a card: chip, hovered row |
| `--color-surface-3` | `#1a2939` | `#e5eeed` | Element on surface-2 |
| `--color-border` | `#263441` | `#cad9d7` | Divider (decorative) |
| `--color-border-2` | `#334351` | `#9ebbb4` | Card and chip outline (decorative) |
| `--color-border-strong` | `#627784` | `#6c8784` | Form controls and meaningful outlines, 3:1 or more |
| `--color-text` | `#eaf2f3` | `#12302e` |  |
| `--color-text-muted` | `#91a5b3` | `#52716e` |  |
| `--color-text-dim` | `#809ba8` | `#52716e` | Dimmest text allowed (AA floor) |
| `--color-accent` | `#69e5bd` | `#13775e` |  |
| `--color-accent-2` | `#28b899` | `#0e846a` |  |
| `--color-on-accent` | `#072b25` | `#ffffff` |  |
| `--color-link` | `#69e5bd` | `#13775e` |  |
| `--color-focus` | `#69e5bd` | `#13775e` |  |
| `--color-brand` | `#0f766e` | `#0f766e` | The logo tile. Same in both themes. |
| `--color-on-brand` | `#ffffff` | `#ffffff` |  |
| `--color-brand-dot` | `#fbbf24` | `#fbbf24` | The logo dot. Same in both themes. |
| `--color-status-pass-text` | `#83eac0` | `#0f5f45` |  |
| `--color-status-pass-border` | `#42735d` | `#9ecdc0` |  |
| `--color-status-pass-bg` | `#14291f` | `#e9f6f1` |  |
| `--color-status-fail-text` | `#ffada6` | `#922f2a` |  |
| `--color-status-fail-border` | `#805354` | `#e0a7a3` |  |
| `--color-status-fail-bg` | `#39282d` | `#fdeceb` |  |
| `--color-status-unknown-text` | `#f8d09d` | `#7a4d13` |  |
| `--color-status-unknown-border` | `#80624c` | `#e3c08c` |  |
| `--color-status-unknown-bg` | `#33291f` | `#fdf3e2` |  |
| `--color-status-skipped-text` | `#b9c7cd` | `#52716e` |  |
| `--color-status-skipped-border` | `#40545a` | `#9ebbb4` |  |
| `--color-status-skipped-bg` | `#16222c` | `#eef4f2` |  |
| `--color-status-synthetic-text` | `#cbb6f4` | `#4b3a70` |  |
| `--color-status-synthetic-border` | `#595276` | `#c3b6dd` |  |
| `--color-status-synthetic-bg` | `#342e4c` | `#f1ecfa` |  |
| `--color-severity-error` | `#fb817c` | `#922f2a` |  |
| `--color-severity-warning` | `#f3b76c` | `#7a4d13` |  |
| `--color-severity-info` | `#91b8fa` | `#2b4f86` |  |
| `--color-preview-bg` | `#21113b` | `#21113b` |  |
| `--color-preview-border` | `#4b286a` | `#4b286a` |  |
| `--color-preview-text` | `#d7cee9` | `#d7cee9` |  |
| `--color-preview-emphasis` | `#ffffff` | `#ffffff` |  |
<!-- END GENERATED: semantic -->

### Picking the right token

| You are colouring… | Use |
| --- | --- |
| The page | `--color-bg`; alternate bands `--color-bg-subtle` |
| A card or panel | `--color-surface` |
| Something on a card (a chip, a hovered row) | `--color-surface-2`, then `--color-surface-3` |
| A divider or card outline | `--color-border`, `--color-border-2` (decorative) |
| An input, select or checkbox outline | `--color-border-strong` (3:1 or more) |
| Body text | `--color-text`; secondary `--color-text-muted`; the faintest allowed `--color-text-dim` |
| A link | `--color-link` |
| A primary button | background `--color-accent`, text `--color-on-accent` |
| The focus ring | `--focus-ring` (uses `--color-focus`) |
| The logo drawn in CSS | `--color-brand`, `--color-on-brand`, `--color-brand-dot` (prefer the logo files) |
| A status chip | `--color-status-<status>-text`, `-border` and `-bg` for `pass`, `fail`, `unknown`, `skipped`, `synthetic` |
| A severity word | `--color-severity-error`, `-warning`, `-info` |
| The synthetic-data banner | `--color-preview-bg`, `-border`, `-text`, `-emphasis` (same in both themes) |

## Do and don't

- **Do** pair every status colour with an icon and a word: Pass ✓, Fail ✕, Unknown !, Skipped ·.
- **Don't** use amber or orange to decorate, to highlight a selection or to mean success. In an interface it means "unknown" or "warning".
- **Don't** use violet for anything except synthetic-data and preview notices.
- **Don't** use brand teal for buttons, links or focus rings; that is the mint/green accent's job.
- **Don't** put small text in amber on light backgrounds (`#fbbf24` on `#f4f8f7` is 1.56:1).
- **Don't** bring back slate (`#0f172a` … `#f8fafc`) or the voice builder's warm greys; they are retired.
- **Don't** hard-code a near-miss of a palette colour. `brand-check` reports the nearest token for every off-palette value.

## Palette

The complete list of colours, and the list `brand-check` accepts as literals (alpha ignored).

<!-- BEGIN GENERATED: palette (scripts/build_tokens.py) -->
| Name | Hex | Notes |
| --- | --- | --- |
| `base.white` | `#ffffff` | |
| `base.black` | `#000000` | Shadows only |
| `navy.950` | `#080e16` | Dark page background |
| `navy.900` | `#0d1420` | |
| `navy.850` | `#101927` | |
| `navy.800` | `#15202f` | |
| `navy.750` | `#1a2939` | |
| `navy.700` | `#263441` | |
| `navy.600` | `#334351` | |
| `mist.50` | `#eaf2f3` | |
| `mist.300` | `#91a5b3` | |
| `mist.400` | `#809ba8` | |
| `mist.500` | `#627784` | |
| `frost.50` | `#f4f8f7` | Light page background |
| `frost.100` | `#f0f5f4` | |
| `frost.150` | `#eaf0ef` | |
| `frost.200` | `#e5eeed` | |
| `frost.300` | `#cad9d7` | |
| `frost.400` | `#9ebbb4` | |
| `frost.500` | `#6c8784` | |
| `frost.700` | `#52716e` | |
| `frost.900` | `#12302e` | |
| `mint.300` | `#69e5bd` | Accent on dark |
| `mint.500` | `#28b899` | |
| `mint.600` | `#0e846a` | |
| `mint.700` | `#13775e` | Accent on light |
| `mint.950` | `#072b25` | Ink on mint |
| `teal.50` | `#f0fdfa` | |
| `teal.100` | `#ccfbf1` | Used by the organization's repository showcase cards |
| `teal.300` | `#5eead4` | |
| `teal.500` | `#14b8a6` | |
| `teal.600` | `#0d9488` | |
| `teal.700` | `#0f766e` | Brand teal, the logo tile |
| `teal.800` | `#115e59` | |
| `teal.950` | `#042f2e` | |
| `amber.400` | `#fbbf24` | The logo dot |
| `amber.500` | `#f59e0b` | |
| `amber.600` | `#d97706` | |
| `amber.700` | `#b45309` | |
| `green.50` | `#e9f6f1` | |
| `green.200` | `#83eac0` | |
| `green.300` | `#9ecdc0` | |
| `green.600` | `#42735d` | |
| `green.800` | `#0f5f45` | |
| `green.950` | `#14291f` | |
| `red.50` | `#fdeceb` | |
| `red.200` | `#ffada6` | |
| `red.250` | `#e0a7a3` | |
| `red.300` | `#fb817c` | |
| `red.600` | `#805354` | |
| `red.800` | `#922f2a` | |
| `red.950` | `#39282d` | |
| `orange.50` | `#fdf3e2` | |
| `orange.200` | `#f8d09d` | |
| `orange.250` | `#e3c08c` | |
| `orange.300` | `#f3b76c` | |
| `orange.600` | `#80624c` | |
| `orange.800` | `#7a4d13` | |
| `orange.950` | `#33291f` | |
| `blue.300` | `#91b8fa` | |
| `blue.800` | `#2b4f86` | |
| `steel.50` | `#eef4f2` | |
| `steel.200` | `#b9c7cd` | |
| `steel.600` | `#40545a` | |
| `steel.900` | `#16222c` | |
| `violet.50` | `#f1ecfa` | |
| `violet.100` | `#d7cee9` | |
| `violet.200` | `#cbb6f4` | |
| `violet.250` | `#c9b7ec` | |
| `violet.300` | `#c3b6dd` | |
| `violet.600` | `#595276` | |
| `violet.700` | `#4b286a` | |
| `violet.800` | `#4b3a70` | |
| `violet.900` | `#342e4c` | |
| `violet.950` | `#21113b` | |
<!-- END GENERATED: palette -->

## Contrast

Every text/background pair defined in `tokens.json`, in both themes, computed with the WCAG 2.x relative luminance formula. The kit's CI fails if any pair falls below its minimum ([0004](decisions/0004-themes-and-accessibility.md)): 4.5:1 for text, 3:1 for focus rings, control boundaries and graphics. Ratios are not rounded up: 4.49:1 fails 4.5:1.

<!-- BEGIN GENERATED: contrast (scripts/build_tokens.py) -->
| Theme | Text or mark | On | Ratio | Needs | Result | Use |
| --- | --- | --- | --- | --- | --- | --- |
| dark | `--color-text` `#eaf2f3` | `--color-bg` `#080e16` | 17.05:1 | 4.5:1 | Pass | Body text and links |
| dark | `--color-text` `#eaf2f3` | `--color-bg-subtle` `#0d1420` | 16.25:1 | 4.5:1 | Pass | Body text and links |
| dark | `--color-text` `#eaf2f3` | `--color-surface` `#101927` | 15.54:1 | 4.5:1 | Pass | Body text and links |
| dark | `--color-text` `#eaf2f3` | `--color-surface-2` `#15202f` | 14.45:1 | 4.5:1 | Pass | Body text and links |
| dark | `--color-text` `#eaf2f3` | `--color-surface-3` `#1a2939` | 13.02:1 | 4.5:1 | Pass | Body text and links |
| dark | `--color-text-muted` `#91a5b3` | `--color-bg` `#080e16` | 7.59:1 | 4.5:1 | Pass | Body text and links |
| dark | `--color-text-muted` `#91a5b3` | `--color-bg-subtle` `#0d1420` | 7.24:1 | 4.5:1 | Pass | Body text and links |
| dark | `--color-text-muted` `#91a5b3` | `--color-surface` `#101927` | 6.92:1 | 4.5:1 | Pass | Body text and links |
| dark | `--color-text-muted` `#91a5b3` | `--color-surface-2` `#15202f` | 6.44:1 | 4.5:1 | Pass | Body text and links |
| dark | `--color-text-muted` `#91a5b3` | `--color-surface-3` `#1a2939` | 5.80:1 | 4.5:1 | Pass | Body text and links |
| dark | `--color-text-dim` `#809ba8` | `--color-bg` `#080e16` | 6.61:1 | 4.5:1 | Pass | Body text and links |
| dark | `--color-text-dim` `#809ba8` | `--color-bg-subtle` `#0d1420` | 6.30:1 | 4.5:1 | Pass | Body text and links |
| dark | `--color-text-dim` `#809ba8` | `--color-surface` `#101927` | 6.02:1 | 4.5:1 | Pass | Body text and links |
| dark | `--color-text-dim` `#809ba8` | `--color-surface-2` `#15202f` | 5.60:1 | 4.5:1 | Pass | Body text and links |
| dark | `--color-text-dim` `#809ba8` | `--color-surface-3` `#1a2939` | 5.05:1 | 4.5:1 | Pass | Body text and links |
| dark | `--color-link` `#69e5bd` | `--color-bg` `#080e16` | 12.49:1 | 4.5:1 | Pass | Body text and links |
| dark | `--color-link` `#69e5bd` | `--color-bg-subtle` `#0d1420` | 11.90:1 | 4.5:1 | Pass | Body text and links |
| dark | `--color-link` `#69e5bd` | `--color-surface` `#101927` | 11.38:1 | 4.5:1 | Pass | Body text and links |
| dark | `--color-link` `#69e5bd` | `--color-surface-2` `#15202f` | 10.58:1 | 4.5:1 | Pass | Body text and links |
| dark | `--color-link` `#69e5bd` | `--color-surface-3` `#1a2939` | 9.54:1 | 4.5:1 | Pass | Body text and links |
| dark | `--color-on-accent` `#072b25` | `--color-accent` `#69e5bd` | 9.80:1 | 4.5:1 | Pass | Text on accent-filled buttons |
| dark | `--color-on-brand` `#ffffff` | `--color-brand` `#0f766e` | 5.47:1 | 4.5:1 | Pass | Text on the brand tile colour |
| dark | `--color-status-pass-text` `#83eac0` | `--color-surface` `#101927` | 12.18:1 | 4.5:1 | Pass | Status words on cards |
| dark | `--color-status-fail-text` `#ffada6` | `--color-surface` `#101927` | 9.90:1 | 4.5:1 | Pass | Status words on cards |
| dark | `--color-status-unknown-text` `#f8d09d` | `--color-surface` `#101927` | 12.18:1 | 4.5:1 | Pass | Status words on cards |
| dark | `--color-status-skipped-text` `#b9c7cd` | `--color-surface` `#101927` | 10.18:1 | 4.5:1 | Pass | Status words on cards |
| dark | `--color-status-synthetic-text` `#cbb6f4` | `--color-surface` `#101927` | 9.69:1 | 4.5:1 | Pass | Status words on cards |
| dark | `--color-status-pass-text` `#83eac0` | `--color-status-pass-bg` `#14291f` | 10.61:1 | 4.5:1 | Pass | Status chip: pass |
| dark | `--color-status-fail-text` `#ffada6` | `--color-status-fail-bg` `#39282d` | 7.77:1 | 4.5:1 | Pass | Status chip: fail |
| dark | `--color-status-unknown-text` `#f8d09d` | `--color-status-unknown-bg` `#33291f` | 9.81:1 | 4.5:1 | Pass | Status chip: unknown |
| dark | `--color-status-skipped-text` `#b9c7cd` | `--color-status-skipped-bg` `#16222c` | 9.32:1 | 4.5:1 | Pass | Status chip: skipped |
| dark | `--color-status-synthetic-text` `#cbb6f4` | `--color-status-synthetic-bg` `#342e4c` | 7.03:1 | 4.5:1 | Pass | Status chip: synthetic data |
| dark | `--color-severity-error` `#fb817c` | `--color-bg` `#080e16` | 7.87:1 | 4.5:1 | Pass | Severity words |
| dark | `--color-severity-error` `#fb817c` | `--color-surface` `#101927` | 7.17:1 | 4.5:1 | Pass | Severity words |
| dark | `--color-severity-error` `#fb817c` | `--color-surface-2` `#15202f` | 6.67:1 | 4.5:1 | Pass | Severity words |
| dark | `--color-severity-warning` `#f3b76c` | `--color-bg` `#080e16` | 10.88:1 | 4.5:1 | Pass | Severity words |
| dark | `--color-severity-warning` `#f3b76c` | `--color-surface` `#101927` | 9.91:1 | 4.5:1 | Pass | Severity words |
| dark | `--color-severity-warning` `#f3b76c` | `--color-surface-2` `#15202f` | 9.22:1 | 4.5:1 | Pass | Severity words |
| dark | `--color-severity-info` `#91b8fa` | `--color-bg` `#080e16` | 9.63:1 | 4.5:1 | Pass | Severity words |
| dark | `--color-severity-info` `#91b8fa` | `--color-surface` `#101927` | 8.77:1 | 4.5:1 | Pass | Severity words |
| dark | `--color-severity-info` `#91b8fa` | `--color-surface-2` `#15202f` | 8.16:1 | 4.5:1 | Pass | Severity words |
| dark | `--color-preview-text` `#d7cee9` | `--color-preview-bg` `#21113b` | 11.50:1 | 4.5:1 | Pass | Preview (synthetic data) banner |
| dark | `--color-preview-emphasis` `#ffffff` | `--color-preview-bg` `#21113b` | 17.38:1 | 4.5:1 | Pass | Preview (synthetic data) banner |
| dark | `--color-focus` `#69e5bd` | `--color-bg` `#080e16` | 12.49:1 | 3:1 | Pass | Focus ring against what it surrounds |
| dark | `--color-focus` `#69e5bd` | `--color-surface` `#101927` | 11.38:1 | 3:1 | Pass | Focus ring against what it surrounds |
| dark | `--color-focus` `#69e5bd` | `--color-surface-2` `#15202f` | 10.58:1 | 3:1 | Pass | Focus ring against what it surrounds |
| dark | `--color-border-strong` `#627784` | `--color-bg` `#080e16` | 4.14:1 | 3:1 | Pass | Form control boundaries |
| dark | `--color-border-strong` `#627784` | `--color-surface` `#101927` | 3.77:1 | 3:1 | Pass | Form control boundaries |
| dark | `--color-accent` `#69e5bd` | `--color-bg` `#080e16` | 12.49:1 | 3:1 | Pass | Accent-filled controls against the page |
| dark | `--color-accent` `#69e5bd` | `--color-surface` `#101927` | 11.38:1 | 3:1 | Pass | Accent-filled controls against the page |
| dark | `--color-brand` `#0f766e` | `--color-bg` `#080e16` | 3.54:1 | 3:1 | Pass | Logo tile against the page |
| light | `--color-text` `#12302e` | `--color-bg` `#f4f8f7` | 13.18:1 | 4.5:1 | Pass | Body text and links |
| light | `--color-text` `#12302e` | `--color-bg-subtle` `#f0f5f4` | 12.82:1 | 4.5:1 | Pass | Body text and links |
| light | `--color-text` `#12302e` | `--color-surface` `#ffffff` | 14.11:1 | 4.5:1 | Pass | Body text and links |
| light | `--color-text` `#12302e` | `--color-surface-2` `#eaf0ef` | 12.24:1 | 4.5:1 | Pass | Body text and links |
| light | `--color-text` `#12302e` | `--color-surface-3` `#e5eeed` | 11.95:1 | 4.5:1 | Pass | Body text and links |
| light | `--color-text-muted` `#52716e` | `--color-bg` `#f4f8f7` | 4.97:1 | 4.5:1 | Pass | Body text and links |
| light | `--color-text-muted` `#52716e` | `--color-bg-subtle` `#f0f5f4` | 4.83:1 | 4.5:1 | Pass | Body text and links |
| light | `--color-text-muted` `#52716e` | `--color-surface` `#ffffff` | 5.32:1 | 4.5:1 | Pass | Body text and links |
| light | `--color-text-muted` `#52716e` | `--color-surface-2` `#eaf0ef` | 4.61:1 | 4.5:1 | Pass | Body text and links |
| light | `--color-text-muted` `#52716e` | `--color-surface-3` `#e5eeed` | 4.51:1 | 4.5:1 | Pass | Body text and links |
| light | `--color-text-dim` `#52716e` | `--color-bg` `#f4f8f7` | 4.97:1 | 4.5:1 | Pass | Body text and links |
| light | `--color-text-dim` `#52716e` | `--color-bg-subtle` `#f0f5f4` | 4.83:1 | 4.5:1 | Pass | Body text and links |
| light | `--color-text-dim` `#52716e` | `--color-surface` `#ffffff` | 5.32:1 | 4.5:1 | Pass | Body text and links |
| light | `--color-text-dim` `#52716e` | `--color-surface-2` `#eaf0ef` | 4.61:1 | 4.5:1 | Pass | Body text and links |
| light | `--color-text-dim` `#52716e` | `--color-surface-3` `#e5eeed` | 4.51:1 | 4.5:1 | Pass | Body text and links |
| light | `--color-link` `#13775e` | `--color-bg` `#f4f8f7` | 5.12:1 | 4.5:1 | Pass | Body text and links |
| light | `--color-link` `#13775e` | `--color-bg-subtle` `#f0f5f4` | 4.98:1 | 4.5:1 | Pass | Body text and links |
| light | `--color-link` `#13775e` | `--color-surface` `#ffffff` | 5.49:1 | 4.5:1 | Pass | Body text and links |
| light | `--color-link` `#13775e` | `--color-surface-2` `#eaf0ef` | 4.76:1 | 4.5:1 | Pass | Body text and links |
| light | `--color-link` `#13775e` | `--color-surface-3` `#e5eeed` | 4.65:1 | 4.5:1 | Pass | Body text and links |
| light | `--color-on-accent` `#ffffff` | `--color-accent` `#13775e` | 5.49:1 | 4.5:1 | Pass | Text on accent-filled buttons |
| light | `--color-on-brand` `#ffffff` | `--color-brand` `#0f766e` | 5.47:1 | 4.5:1 | Pass | Text on the brand tile colour |
| light | `--color-status-pass-text` `#0f5f45` | `--color-surface` `#ffffff` | 7.66:1 | 4.5:1 | Pass | Status words on cards |
| light | `--color-status-fail-text` `#922f2a` | `--color-surface` `#ffffff` | 7.89:1 | 4.5:1 | Pass | Status words on cards |
| light | `--color-status-unknown-text` `#7a4d13` | `--color-surface` `#ffffff` | 7.25:1 | 4.5:1 | Pass | Status words on cards |
| light | `--color-status-skipped-text` `#52716e` | `--color-surface` `#ffffff` | 5.32:1 | 4.5:1 | Pass | Status words on cards |
| light | `--color-status-synthetic-text` `#4b3a70` | `--color-surface` `#ffffff` | 9.82:1 | 4.5:1 | Pass | Status words on cards |
| light | `--color-status-pass-text` `#0f5f45` | `--color-status-pass-bg` `#e9f6f1` | 6.90:1 | 4.5:1 | Pass | Status chip: pass |
| light | `--color-status-fail-text` `#922f2a` | `--color-status-fail-bg` `#fdeceb` | 6.90:1 | 4.5:1 | Pass | Status chip: fail |
| light | `--color-status-unknown-text` `#7a4d13` | `--color-status-unknown-bg` `#fdf3e2` | 6.59:1 | 4.5:1 | Pass | Status chip: unknown |
| light | `--color-status-skipped-text` `#52716e` | `--color-status-skipped-bg` `#eef4f2` | 4.78:1 | 4.5:1 | Pass | Status chip: skipped |
| light | `--color-status-synthetic-text` `#4b3a70` | `--color-status-synthetic-bg` `#f1ecfa` | 8.47:1 | 4.5:1 | Pass | Status chip: synthetic data |
| light | `--color-severity-error` `#922f2a` | `--color-bg` `#f4f8f7` | 7.37:1 | 4.5:1 | Pass | Severity words |
| light | `--color-severity-error` `#922f2a` | `--color-surface` `#ffffff` | 7.89:1 | 4.5:1 | Pass | Severity words |
| light | `--color-severity-error` `#922f2a` | `--color-surface-2` `#eaf0ef` | 6.84:1 | 4.5:1 | Pass | Severity words |
| light | `--color-severity-warning` `#7a4d13` | `--color-bg` `#f4f8f7` | 6.77:1 | 4.5:1 | Pass | Severity words |
| light | `--color-severity-warning` `#7a4d13` | `--color-surface` `#ffffff` | 7.25:1 | 4.5:1 | Pass | Severity words |
| light | `--color-severity-warning` `#7a4d13` | `--color-surface-2` `#eaf0ef` | 6.28:1 | 4.5:1 | Pass | Severity words |
| light | `--color-severity-info` `#2b4f86` | `--color-bg` `#f4f8f7` | 7.65:1 | 4.5:1 | Pass | Severity words |
| light | `--color-severity-info` `#2b4f86` | `--color-surface` `#ffffff` | 8.19:1 | 4.5:1 | Pass | Severity words |
| light | `--color-severity-info` `#2b4f86` | `--color-surface-2` `#eaf0ef` | 7.10:1 | 4.5:1 | Pass | Severity words |
| light | `--color-preview-text` `#d7cee9` | `--color-preview-bg` `#21113b` | 11.50:1 | 4.5:1 | Pass | Preview (synthetic data) banner |
| light | `--color-preview-emphasis` `#ffffff` | `--color-preview-bg` `#21113b` | 17.38:1 | 4.5:1 | Pass | Preview (synthetic data) banner |
| light | `--color-focus` `#13775e` | `--color-bg` `#f4f8f7` | 5.12:1 | 3:1 | Pass | Focus ring against what it surrounds |
| light | `--color-focus` `#13775e` | `--color-surface` `#ffffff` | 5.49:1 | 3:1 | Pass | Focus ring against what it surrounds |
| light | `--color-focus` `#13775e` | `--color-surface-2` `#eaf0ef` | 4.76:1 | 3:1 | Pass | Focus ring against what it surrounds |
| light | `--color-border-strong` `#6c8784` | `--color-bg` `#f4f8f7` | 3.61:1 | 3:1 | Pass | Form control boundaries |
| light | `--color-border-strong` `#6c8784` | `--color-surface` `#ffffff` | 3.86:1 | 3:1 | Pass | Form control boundaries |
| light | `--color-accent` `#13775e` | `--color-bg` `#f4f8f7` | 5.12:1 | 3:1 | Pass | Accent-filled controls against the page |
| light | `--color-accent` `#13775e` | `--color-surface` `#ffffff` | 5.49:1 | 3:1 | Pass | Accent-filled controls against the page |
| light | `--color-brand` `#0f766e` | `--color-bg` `#f4f8f7` | 5.11:1 | 3:1 | Pass | Logo tile against the page |
<!-- END GENERATED: contrast -->

## Where the values came from

The interface colours are the website's approved design (`pick-your-ai-website` `src/styles/mock.css`, `:root` and `html.light`) with the contrast floor fixes from its `src/styles/index.css` built in. One value differs: light-theme dim text uses the muted grey `#52716e` instead of `#55706c` (ΔE 1.2, not visible). The status colours come from the website's badges (`index.css`, `.badge-*`). Brand teal and amber come from `.github/assets/favicon.svg`; the teal scale from the `.github` README's brand tokens. Name mappings from each project's old variables to these tokens are in [`tokens/README.md`](tokens/README.md#mapping-from-project-variables).
