# Typography

Sources: `pick-your-ai-website` [`src/styles/fonts.css`](https://github.com/Pick-Your-AI/pick-your-ai-website/blob/main/src/styles/fonts.css) and [`src/styles/mock.css`](https://github.com/Pick-Your-AI/pick-your-ai-website/blob/main/src/styles/mock.css) (`:root` variables `--display`, `--body`, `--mono`, and `body { font-size: 14px }`).

| Role                 | Family        | Fallbacks in CSS                       | Weights shipped    | Source                              |
| -------------------- | ------------- | -------------------------------------- | ------------------ | ----------------------------------- |
| Display (headings)   | Space Grotesk | `'Space Grotesk Fallback', sans-serif` | variable, 400–700  | `fonts.css`, `mock.css` `--display` |
| Body                 | DM Sans       | `'DM Sans Fallback', sans-serif`       | variable, 400–700  | `fonts.css`, `mock.css` `--body`    |
| Labels, ids, figures | IBM Plex Mono | `'IBM Plex Mono Fallback', monospace`  | static 400 and 600 | `fonts.css`, `mock.css` `--mono`    |

- All three are self-hosted under the SIL Open Font License 1.1 (`fonts.css` header comment; licence texts in the website's `docs/ASSETS.md`). Using them in marketing material is allowed by that licence; keep the licence notice if you redistribute the font files. Confirm in the licence text before redistributing: **to verify**.
- Base body size on the website: 14px (`mock.css`). Type scale for marketing material: not defined yet.

## Discrepancy to resolve

The `.github` README says "Use system sans for UI and monospace for technical labels", and the org banner SVGs use `system-ui, -apple-system, Segoe UI, sans-serif` (`.github` `assets/banner-*.svg`). The website uses the three families above. Which applies to slides, social cards and print is **to define**. Interim rule: website and web-based graphics use the families above; documents that cannot embed fonts use system sans.
