# Generated Image Provenance

This file records provenance for generated image assets in `Pick-Your-AI/pick-your-ai-brand-kit`, following [`imagery.md`](../imagery.md#provenance-required-for-every-generated-image) and `github-showcase-skill` art-direction rules. Official Pick Your AI logo files live under [`logo/`](../logo/README.md) and are never generated with an image model.

## assets/icon.png

- **Used in:** Repository icon (`assets/icon.png`), composited by `showcase.py` into `docs/images/banner.png`, `docs/images/card.svg`, and the repository social preview.
- **Date:** 2026-12-17 (UTC)
- **Tool and model:** Codex CLI 0.177.4 / `gpt-6.2-astra` (`image_gen.generation`, C2PA `ChatGPT gpt-image`)
- **Seed:** not supported
- **Reference images:** none
- **Alt text:** Illustration: three fanned colour swatch cards in brand teal above a horizontal ruler bar, with one amber dot in the upper-right corner.
- **Prompt:** (verbatim, fenced)

```text
Use your image generation capability to create ONE image. Do not create, modify, or inspect any files.

NEON NIGHT REPO ICON · Pick-Your-AI/pick-your-ai-brand-kit

Create one square 1024 × 1024 px image of a single repository glyph.
Use a simple flat geometric silhouette with crisp vector-style strokes and one small accent spark.
Fill the entire background with one perfectly flat, untextured #F0FDFA colour: no vignette, texture, gradient, shadow, floor or glow in the background. Keep the glyph inside the central 688 × 688 px square.
Size class DIAGONAL: the mass runs corner to corner inside a 656 × 656 px box.

GLYPH: Fanned colour swatch cards with a type ruler. Three blank rounded-rectangle colour swatch cards fanned out like a paint-chip deck, joined by one small pivot circle at their lower-left corners, each card drawn as a thin continuous outline with an empty rectangular window near its top and no writing. Along the bottom edge lies a short straight ruler bar with evenly spaced tick marks and no numbers. Flat geometric shapes, even stroke weight, nothing else.
SPARK PLACEMENT: One small filled round dot in the upper-right corner of the frontmost swatch card.
PALETTE: flat outline #0F766E; one filled spark dot in #B45309; perfectly flat background #F0FDFA.
The spark is the only filled shape and the only element in #B45309; keep the glyph outline in #0F766E so the spark remains distinct at small sizes.

No text, letters, numbers, words, logos, brand marks, human figures, faces, robots, brains, violet/purple tones, neon glow, gradients, 3D shading, drop shadows, frames, tiles, or third-party IP. Nothing within the outer 15% margin.

Produce one image.
Render as a flat glyph in the light-surface inks (#0F766E and #B45309 on #F0FDFA), without a tile or glow, crisp edges, uniform stroke width, no noise or paper grain. Do not render the repository name in the image.
```

- **Images requested:** 1 image per invocation across 4 serial single-image invocations; **selected:** 2 (reason: first survivor passing all 12 strict automated QA checks — 4.76:1 contrast on `#F0FDFA`, ΔE 5.0 family ink, clean OCR — and crisp 48 px readability with clean separation between swatch deck and ruler).
  - Candidate 1 (rejected — failed OCR `no-text: Vi`): session `01a28294-2fd4-7590-b30a-7d3020f91b82`, `$CODEX_HOME/generated_images/01a28294-2fd4-7590-b30a-7d3020f91b82/exec-49c65d07-ae1b-4be4-a000-5fc81e3dbb54.png`
  - Candidate 2 (**selected**): session `01a28294-9591-77e1-bd56-808c8cef0494`, `$CODEX_HOME/generated_images/01a28294-9591-77e1-bd56-808c8cef0494/exec-49fa0856-a448-4456-b8d9-1df44686aa3a.png`
  - Candidate 3 (passing backup, not selected — candidate 2 selected first in generation order): session `01a28295-01a6-7c82-a177-57e4b4d112a7`, `$CODEX_HOME/generated_images/01a28295-01a6-7c82-a177-57e4b4d112a7/exec-19edc29c-15cc-49c7-b4cb-e35f283d2491.png`
  - Candidate 4 (passing backup, not selected — candidate 2 selected first in generation order): session `01a28295-5f8d-7153-9285-f1cead9c3d36`, `$CODEX_HOME/generated_images/01a28295-5f8d-7153-9285-f1cead9c3d36/exec-9bb0fdac-87f2-4eef-a870-40259d6b9ec3.png`
- **Post-processing:** `showcase.py 1.0.0 content icon normalize --ground auto --strict --min-contrast 4.5 --ocr` (keyed `#E6FAF7` to transparent, trimmed `[202, 185, 1053, 1099]`, Lanczos resized to 688 px longest side inside 1024×1024 RGBA); output sha256 `260b3323c5e4480e9ff0adc051a5eaae9eeda37258bbf50a7ad6346fde3d94fc`; size `198.4 KB` (`203,170` bytes).
- **Originals:** Kept outside the repository under local `$CODEX_HOME/generated_images/`; only the normalized `assets/icon.png` is committed.
