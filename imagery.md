# Imagery

Rules for illustrations, banners, social cards, icons, screenshots and anything generated with an image model. They come from the practice already used in [`.github/assets/PROMPTS.md`](https://github.com/Pick-Your-AI/.github/blob/main/assets/PROMPTS.md) and the website's `docs/ASSETS.md`, aligned with [0001 Palette](decisions/0001-palette.md) and [0002 Logo](decisions/0002-logo-and-name.md).

## Illustrations

**Style:** precise, engineered, friendly isometric illustrations of modular, unbranded parts: model chips, GPU cards, database cylinders, tool blocks, guardrail shields, trays and stacked layers. Orthographic camera, soft light from the upper left, matte surfaces, clean bevels, generous empty space.

**Colour:**

| Use | Colours |
| --- | --- |
| Surfaces | Brand teal scale: `#0f766e`, `#115e59`, `#14b8a6`, `#5eead4` |
| Highlights | `#f0fdfa` |
| Dark backgrounds | Navy `#080e16` or deep teal `#042f2e` (a gradient between them is fine) |
| Light backgrounds | `#f4f8f7` or `#f0fdfa` |
| The accent | **Exactly one** small amber `#fbbf24` element, echoing the logo dot. No other gold, yellow or orange. |

**Never:** text, letters or numbers; logos or trademarks (ours or anyone's); UI or screenshots dressed up as product; robots, brains, faces or people; purple or violet (reserved for synthetic-data notices); neon glow; neural-network webs.

Illustrations are conceptual. Never present one as a screenshot or as evidence of what the product can do.

## Text and the logo go on top, never inside

Generate the illustration without text, then set real type and place the kit's logo files on it. Leave room: the left third of a wide banner, the left half of a social card. Use Space Grotesk for headings and DM Sans for supporting lines ([typography.md](typography.md)), and the horizontal lockup from [`logo/`](logo/README.md) with its clear space.

## Provenance (required for every generated image)

Record these next to the image (a `PROMPTS.md`, `ASSETS.md` or provenance JSON in the same repository) when it is added:

- output file names and where they are used;
- date (UTC), tool and model **as the tool reported them** (write "not reported" rather than guessing);
- the exact prompt, verbatim, and any reference images;
- the seed, if the tool supports one;
- which variant was selected and why (rejected variants and the reason);
- post-processing: crops, resizes, quantisers and encoders with versions;
- alt text;
- where the full-size originals are kept (do not commit large originals).

## Sizes

| Asset | Size | Notes |
| --- | --- | --- |
| Organization or README banner | 1600 × 500 | A dark and a light version, switched with `<picture>` and `prefers-color-scheme` |
| README showcase banner | 2560 × 720 | Text-free illustration with typeset repository name |
| GitHub repository social card | 1280 × 640 | Keep text inside the left half; GitHub crops edges in some views |
| Open Graph / social card | 1200 × 630 | JPEG or WebP; aim under 100 KB (the website's card is 53 KB) |
| Feature or tier icon | 128 × 128, transparent | Large simple silhouette, readable at 48 px |
| App icon, avatar | From `logo/png/mark-1024.png` | Keep the tile, the "P" and the dot unchanged |
| Favicon | `logo/favicon.svg`, plus `logo/png/mark-32.png`, `mark-180.png` (Apple touch), `mark-192.png` and `mark-512.png` (web manifest) | |

## Screenshots and photos

- Screenshots show the product as it is: keep the preview banner and the "synthetic" labels in view; crop, never edit content.
- No photos or recordings of real people, and no real voices, without their consent.
- No vendor product photos or logos without a licence.

## Alt text

- Informative images say what is shown and that it is an illustration: "Illustration: seven stacked layers of modular AI components connected by dependency lines".
- Decorative images get `alt=""` when nearby text says the same thing.

## Before you publish an image

- [ ] Only palette colours; exactly one amber accent; no violet
- [ ] No text, logos, faces, people, robots or brains inside the illustration
- [ ] Typeset text and the logo added separately, outside the logo's clear space rules
- [ ] Provenance recorded
- [ ] Alt text written
- [ ] Right size; light and dark versions for README banners
