# Logo

Decided in [0002 Logo, wordmark and name](../decisions/0002-logo-and-name.md). The mark is the existing teal "P" tile with the amber dot, unchanged. Every file here is generated from that geometry by [`scripts/build_logo.py`](../scripts/build_logo.py); the wordmark is outlined from Space Grotesk Bold, so no file depends on an installed font.

## Files

| File | Use |
| --- | --- |
| [`mark.svg`](mark.svg) | The mark, full colour. Works on light and dark backgrounds. |
| [`favicon.svg`](favicon.svg) | The same mark, byte-for-byte the original `favicon.svg` already used by `.github` and the website. Use it as the browser favicon. |
| `favicon.ico` | 16, 32 and 48 px in one file, for browsers and tools that ask for `/favicon.ico` |
| [`lockup-horizontal-on-dark.svg`](lockup-horizontal-on-dark.svg), [`lockup-horizontal-on-light.svg`](lockup-horizontal-on-light.svg) | Default lockup for headers, banners and documents |
| [`lockup-stacked-on-dark.svg`](lockup-stacked-on-dark.svg), [`lockup-stacked-on-light.svg`](lockup-stacked-on-light.svg) | Square spaces: posters, slides, avatars with room for text |
| `mark-mono-navy.svg`, `lockup-horizontal-mono-navy.svg`, `lockup-stacked-mono-navy.svg` | Single colour (navy `#080e16`) for one-colour print, stamps, engraving; the "P" and dot are cut out |
| `mark-mono-white.svg`, `lockup-horizontal-mono-white.svg`, `lockup-stacked-mono-white.svg` | Single colour white, for photos and for teal or other coloured backgrounds |
| [`png/`](png/) | PNG exports with transparent backgrounds: the mark at 16, 32, 48, 64, 128, 180, 192, 256, 512 and 1024 px; horizontal lockups 64 and 256 px tall; stacked lockups 256 and 1024 px tall; single-colour marks at 512 px |
| [`checksums.txt`](checksums.txt) | SHA-256 of every file above. `brand-check` uses it to spot copies that are stale or edited. |
| [`retired-checksums.txt`](retired-checksums.txt) | Checksums of logo files from earlier releases that must be replaced. Empty in v1.0.0. |

"On dark" and "on light" differ only in the wordmark colours: "Pick Your" in the text colour and "AI" in the accent (`#eaf2f3` and `#69e5bd` on dark, `#12302e` and `#13775e` on light). The mark itself is the same in both.

Copy files as they are; do not re-export or optimise them, or the checksums will not match. App icons that need platform-specific shapes (Android adaptive icons, iOS app icons) start from `png/mark-1024.png` or `mark.svg` and keep the tile, the "P" and the dot unchanged.

## Construction

The mark is drawn on a 32-unit grid: a rounded square with corner radius 7 in brand teal `#0f766e`, a white "P" stroke 3 units wide (`M9 23V9h7a5 5 0 0 1 0 10h-3v4z`, round joins), and an amber `#fbbf24` dot of radius 2.5 centred at (23, 22).

| Lockup | Wordmark size | Gap | Alignment |
| --- | --- | --- | --- |
| Horizontal | 0.62 × mark height | 0.32 × mark height | Cap height centred on the mark |
| Stacked | 0.45 × mark height | 0.25 × mark height above the cap height | Mark and wordmark centred |

## Clear space

Keep a quarter of the mark's height free on every side: 8 units of the 32-unit tile, so 8 px around a 32 px mark. Nothing enters it: no text, edges, other logos or busy image detail. The same rule applies to both lockups, measured from the mark's height.

## Minimum size

| Asset | Screen | Print |
| --- | --- | --- |
| Mark | 24 px (16 px only as a browser favicon) | 6 mm |
| Horizontal lockup | 24 px mark height | 6 mm mark height |
| Stacked lockup | 64 px total height | 16 mm total height |

Below these sizes use the mark alone.

## Misuse

Do not:

- recolour the tile, the "P" or the dot, or swap in the old mint tile from the website header;
- redraw, trace or regenerate the mark with an image model;
- change the corner radius, stretch, skew or rotate it;
- add shadows, outlines, gradients, glows or textures;
- place the full-colour mark on busy photos or on teal (use the white single-colour version);
- retype the wordmark in another font, remove its spaces ("PickYourAI") or add a dot ("PickYour.AI");
- crowd it inside its clear space, or put the logo inside a sentence instead of writing the name;
- lock it up with another organization's logo without owner approval.

## Use of the name and logo

The kit's [MIT licence](../LICENSE) covers its code, documentation and design tokens. **The Pick Your AI name, the mark and the lockups are not covered by it.** Anyone may use the name and these unmodified files to refer to Pick Your AI accurately (articles, links, "listed on" badges), as long as the use does not suggest endorsement or partnership and the logo does not become part of another product's name or logo. Do not add ™ or ® ([0002](../decisions/0002-logo-and-name.md)).

## Regenerating

```sh
pip install -r scripts/requirements-logo.txt   # plus librsvg (rsvg-convert) and ImageMagick
python scripts/build_logo.py                   # rewrites the SVGs, PNGs, favicon.ico and checksums.txt
```

Regenerating changes PNG bytes whenever the rasteriser version changes. Do it only when the logo actually changes, and list the old checksums in `retired-checksums.txt` in the same release.
