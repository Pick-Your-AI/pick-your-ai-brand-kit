# Typography

Decided in [0003 Typography and font hosting](decisions/0003-typography.md). Files and licences: [`fonts/`](fonts/README.md). Sizes and stacks: the `--font-*`, `--line-height-*` and `--letter-spacing-*` tokens in [`tokens/tokens.css`](tokens/tokens.css).

## Families

| Role | Family | Token | Weights | Use it for |
| --- | --- | --- | --- | --- |
| Display | Space Grotesk | `--font-display` | 400–700 | Headings, the wordmark, large figures, hero numbers |
| Body | DM Sans | `--font-body` | 400–700 | Running text, buttons, form controls, navigation |
| Mono | IBM Plex Mono | `--font-mono` | 400, 600 | Uppercase eyebrows and badges, ids, code, figures in tables |

The stacks end in metric-matched fallback faces and then system fonts:

```css
--font-display: "Space Grotesk", "Space Grotesk Fallback", system-ui, sans-serif;
--font-body: "DM Sans", "DM Sans Fallback", system-ui, sans-serif;
--font-mono: "IBM Plex Mono", "IBM Plex Mono Fallback", ui-monospace, monospace;
```

## Loading

- **Self-host.** Serve the files from your own origin with [`fonts/fonts.css`](fonts/fonts.css). Never link Google Fonts, Adobe Fonts or any font CDN; `brand-check` fails on it.
- Preload the display and body files if they render above the fold.
- `font-display: swap` for display and body, `optional` for mono.
- No `unicode-range` unless you have checked it covers every character you render (the website found that Google's default Latin range drops `→ ≥ ≠ ≤ ✓ ✕`).

## Type scale

| Token | Size | Typical use |
| --- | --- | --- |
| `--font-size-2xs` | 10 px | Uppercase mono eyebrows and badges |
| `--font-size-xs` | 11 px | Micro labels |
| `--font-size-sm` | 12 px | Secondary text, table meta |
| `--font-size-md` | 13 px | Navigation, dense tables |
| `--font-size-base` | 14 px | Interface body text |
| `--font-size-lg` | 16 px | Reading body text (articles, docs) |
| `--font-size-xl` | 18 px | Lead paragraphs |
| `--font-size-2xl` | 21 px | Header wordmark, small headings |
| `--font-size-3xl` | 24 px | Section headings |
| `--font-size-4xl` | 30 px | Page headings |
| `--font-size-5xl` | 40 px | Large page headings |
| `--font-size-6xl` | 55 px | Hero headings |

| Token | Value | Use |
| --- | --- | --- |
| `--line-height-tight` | 1.15 | Display headings |
| `--line-height-snug` | 1.35 | Short UI text, cards |
| `--line-height-normal` | 1.6 | Body text |
| `--line-height-relaxed` | 1.75 | Long-form reading |
| `--letter-spacing-tight` | −0.03 em | Display headings, the wordmark |
| `--letter-spacing-label` | 0.06 em | Uppercase mono badges |
| `--letter-spacing-eyebrow` | 0.15 em | Uppercase mono eyebrows |

## Patterns

```css
h1 {
  font: var(--font-weight-bold) var(--font-size-4xl) / var(--line-height-tight) var(--font-display);
  letter-spacing: var(--letter-spacing-tight);
}
.eyebrow {
  font: var(--font-weight-semibold) var(--font-size-2xs) var(--font-mono);
  letter-spacing: var(--letter-spacing-eyebrow);
  text-transform: uppercase;
  color: var(--color-accent);
}
.figures,
table {
  font-variant-numeric: tabular-nums;
}
```

## Numerals

- Use `font-variant-numeric: tabular-nums` wherever figures line up: tables, prices, counts, scores.
- Use IBM Plex Mono for ids, versions, hashes and figures read character by character.

## The wordmark

The wordmark is type too: **Pick Your AI** in Space Grotesk Bold, letter spacing −0.03 em, "AI" in `--color-accent`. Use the outlined files in [`logo/`](logo/README.md); live text is allowed in web headers next to the mark file ([0002](decisions/0002-logo-and-name.md)):

```html
<a class="brand" href="/">
  <img class="brand-mark" src="/brand/mark.svg" alt="" width="32" height="32">
  <span class="brand-name">Pick Your <span>AI</span></span>
</a>
```

```css
.brand-name {
  font: var(--font-weight-bold) var(--font-size-2xl) / 1 var(--font-display);
  letter-spacing: var(--letter-spacing-tight);
  color: var(--color-text);
}
.brand-name span {
  color: var(--color-accent);
}
```

## Where web fonts cannot load

Email, PDFs that cannot embed fonts and native app chrome use the system fallbacks at the end of each stack. Documents and slides use the three families where installed and system sans otherwise. Anything showing the wordmark uses the logo files.
