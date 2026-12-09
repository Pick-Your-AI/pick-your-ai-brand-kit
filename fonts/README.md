# Fonts

The three brand typefaces ([0003](../decisions/0003-typography.md)), ready to self-host.

| File | Family | Weights | Licence | SHA-256 |
| --- | --- | --- | --- | --- |
| `space-grotesk-var.woff2` | Space Grotesk | variable 300–700 (the brand uses 400–700) | [OFL 1.1](OFL-SpaceGrotesk.txt) | `0640890476fc1198ab4de571fb658de443c4d85b66466ec09534a8737ab1ce9d` |
| `dm-sans-var.woff2` | DM Sans | variable 100–1000 (the brand uses 400–700) | [OFL 1.1](OFL-DMSans.txt) | `9fea608a947e67020c33cad9a6fe3d60c54119dfb8cff87768a8117a15ed7543` |
| `ibm-plex-mono-400.woff2` | IBM Plex Mono | 400 | [OFL 1.1](OFL-IBMPlexMono.txt) | `08949f728dc52d528e69b1667d15c89a5686a4ee9a296ff90983985f99c380f7` |
| `ibm-plex-mono-600.woff2` | IBM Plex Mono | 600 | [OFL 1.1](OFL-IBMPlexMono.txt) | `0d1f0b8d0722224e32e9f28261bdc86c79115be73444ae5eceb73976a1bcdf83` |

## Where they come from

Unmodified copies of the Google Fonts Latin releases, taken from `pick-your-ai-website` `fonts-src/` at commit `fcdd813` (where they are kept as the pristine sources of the website's own subsets). Each covers Basic Latin and Latin-1 Supplement. The copyright and licence-URL records in each file's name table are intact.

## Using them

1. Copy the four `.woff2` files and [`fonts.css`](fonts.css) into one folder you serve from your own origin, keeping the `/*! pick-your-ai-brand-kit vX.Y.Z` header line.
2. Import `fonts.css` before [`tokens.css`](../tokens/tokens.css) and set text with the tokens: `font-family: var(--font-body)`, `var(--font-display)` or `var(--font-mono)`.
3. Preload what renders above the fold:

   ```html
   <link rel="preload" href="/fonts/space-grotesk-var.woff2" as="font" type="font/woff2" crossorigin>
   <link rel="preload" href="/fonts/dm-sans-var.woff2" as="font" type="font/woff2" crossorigin>
   ```

You may subset the files for your project to save bytes, as the website does. Keep the name table's copyright (ID 0) and licence URL (ID 14) records, and keep the licence text with any copy you distribute. IBM Plex Mono's licence names "Plex" as a Reserved Font Name: read section 3 of the OFL and its FAQ before distributing a modified file under that name.

Native apps may bundle the same files; the OFL allows it with the licence included.
