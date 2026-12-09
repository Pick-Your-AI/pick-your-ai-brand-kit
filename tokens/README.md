# Design tokens

The piece every project imports.

| File | What it is |
| --- | --- |
| [`tokens.json`](tokens.json) | **Source of truth.** W3C Design Tokens (DTCG) format with string values (`"#0f766e"`, `"14px"`, `"200ms"`) and `{palette.teal.700}` aliases. |
| [`tokens.css`](tokens.css) | Generated CSS custom properties: palette, both themes, type, space, radius, shadow, focus, target size and motion. |
| [`tokens.flat.json`](tokens.flat.json) | Generated resolved values for anything that is not CSS: native apps, canvas drawing, image scripts. |

Never edit the generated files. Change `tokens.json`, then run:

```sh
python scripts/build_tokens.py          # regenerate tokens.css, tokens.flat.json and the tables in colours.md
python scripts/build_tokens.py --check  # what CI runs: fails on invalid tokens, stale outputs or a contrast pair below its floor
```

## Using the tokens

### 1. Vendor a released copy (recommended)

Copy `tokens/tokens.css` from a release tag into your project and keep its first-line header (`/*! pick-your-ai-brand-kit v1.0.0 | …`). The header is how `brand-check` and the release pull requests find your copy and its version. Self-hosting keeps Content-Security-Policies at `style-src 'self'` and makes no third-party request.

```sh
curl -fsSLo src/styles/brand/tokens.css \
  https://raw.githubusercontent.com/Pick-Your-AI/pick-your-ai-brand-kit/v1.0.0/tokens/tokens.css
```

Or with the kit checked out next to your project: `python ../pick-your-ai-brand-kit/scripts/vendor.py --repo . --to v1.0.0`.

Import it before your own styles:

```css
@import "./brand/tokens.css";

.button-primary {
  background: var(--color-accent);
  color: var(--color-on-accent);
  border-radius: var(--radius-md);
}
.button-primary:focus-visible {
  outline: var(--focus-ring);
  outline-offset: var(--focus-offset);
}
```

### 2. Link a pinned copy (prototypes, internal pages)

Always pin a full version, never a branch:

- `https://cdn.jsdelivr.net/gh/Pick-Your-AI/pick-your-ai-brand-kit@v1.0.0/tokens/tokens.css`
- `https://raw.githubusercontent.com/Pick-Your-AI/pick-your-ai-brand-kit/v1.0.0/tokens/tokens.css` (served as `text/plain`, so browsers will not apply it as a stylesheet; use it for downloads)

A CDN link is a third-party request; production sites vendor instead.

### Themes

`tokens.css` follows the visitor's system setting. To let visitors choose, set one of these on `<html>` and store the choice ([0004](../decisions/0004-themes-and-accessibility.md)):

```html
<html class="dark">            <!-- or class="light" -->
<html data-theme="light">      <!-- or data-theme="dark" -->
```

`data-theme` also works on any element, so a block can stay dark inside a light page.

### Versions

Releases follow semantic versioning: patch for fixes that change no value, minor for new tokens or changed values, major for renamed or removed tokens. Tags: `v1.0.0` (exact) and `v1` (moves to the latest 1.x). See [CHANGELOG](../CHANGELOG.md).

## Token names

| Group | Names |
| --- | --- |
| Theme colours | `--color-bg`, `--color-bg-subtle`, `--color-surface`, `--color-surface-2`, `--color-surface-3`, `--color-border`, `--color-border-2`, `--color-border-strong`, `--color-text`, `--color-text-muted`, `--color-text-dim`, `--color-accent`, `--color-accent-2`, `--color-on-accent`, `--color-link`, `--color-focus`, `--color-brand`, `--color-on-brand`, `--color-brand-dot`, `--color-status-{pass,fail,unknown,skipped,synthetic}-{text,border,bg}`, `--color-severity-{error,warning,info}`, `--color-preview-{bg,border,text,emphasis}` |
| Palette | `--palette-<hue>-<step>`, for example `--palette-teal-700` |
| Type | `--font-display`, `--font-body`, `--font-mono`, `--font-weight-{regular,medium,semibold,bold}`, `--font-size-{2xs,xs,sm,md,base,lg,xl,2xl,3xl,4xl,5xl,6xl}`, `--line-height-{tight,snug,normal,relaxed}`, `--letter-spacing-{tight,normal,label,eyebrow}` |
| Layout | `--space-1` … `--space-8` (4 px to 64 px), `--radius-{sm,md,lg,pill}`, `--shadow-floating` |
| Interaction | `--focus-width`, `--focus-offset`, `--focus-ring`, `--target-min`, `--target-comfortable`, `--motion-duration-{fast,base,slow}`, `--motion-easing-standard` |

## Mapping from project variables

### Website (`src/styles/mock.css` and `index.css`)

| Website | Kit |
| --- | --- |
| `--bg` | `--color-bg` |
| `--bg2` | `--color-bg-subtle` |
| `--surface` | `--color-surface` |
| `--surface2` | `--color-surface-2` |
| `--surface3` | `--color-surface-3` |
| `--line` | `--color-border` |
| `--line2` | `--color-border-2` |
| `--text` | `--color-text` |
| `--muted` | `--color-text-muted` |
| `--dim` (after the `index.css` floor fix) | `--color-text-dim` |
| `--accent` | `--color-accent` |
| `--accent2` | `--color-accent-2` |
| `--on-accent` (`index.css`) | `--color-on-accent` |
| `--red` / `--orange` / `--blue` | `--color-severity-error` / `-warning` / `-info` |
| `.badge-pass`, `-fail`, `-unknown`, `-skipped`, `-synthetic` colours | `--color-status-<status>-{text,border,bg}` |
| `.demo-banner` colours | `--color-preview-{bg,border,text,emphasis}` |
| `--display` / `--body` / `--mono` | `--font-display` / `--font-body` / `--font-mono` |
| `--radius` (12px) | `--radius-lg` |
| `--shadow` | `--shadow-floating` |

### Leaderboard (`apps/web/src/styles/tokens.css`)

| Leaderboard | Kit |
| --- | --- |
| `--color-bg`, `--color-surface`, `--color-text`, `--color-text-muted`, `--color-border`, `--color-border-strong`, `--color-link`, `--color-focus`, `--color-on-accent` | Same names |
| `--color-surface-sunken` | `--color-surface-2` |
| `--color-brand` used for buttons, tabs and links | `--color-accent` (brand teal is for the logo only) |
| `--color-on-brand` on those buttons | `--color-on-accent` |
| `--color-accent` (amber highlight) | `--color-accent` (now mint/green; amber is reserved for unknown and warning) |
| `--health-ok` / `--health-warn` / `--health-error` | `--color-status-pass-text` / `--color-severity-warning` / `--color-severity-error` |
| `--font-sans` / `--font-mono` | `--font-body` / `--font-mono` |
| `--space-1` … `--space-8` | Same names and values |
| `--radius` (6px) | `--radius-sm` (5px) |
| `--focus-width` (3px) | `--focus-width` (2px) with `--focus-offset` |

### Voice builder (`app/index.html`)

| Voice builder | Kit |
| --- | --- |
| `--bg` | `--color-bg` |
| `--surface`, `--panel`, `--popover` | `--color-surface`, `--color-surface-2` |
| `--well` | `--color-bg-subtle` |
| `--fg`, `--ink`, `--text` | `--color-text` |
| `--muted` / `--dim` | `--color-text-muted` / `--color-text-dim` |
| `--border` / `--border-strong` | `--color-border-2` / `--color-border-strong` |
| `--accent` / `--on-accent` | `--color-accent` / `--color-on-accent` |
| `--ok` / `--warn` / `--bad` | `--color-status-pass-text` / `--color-severity-warning` / `--color-severity-error` |
