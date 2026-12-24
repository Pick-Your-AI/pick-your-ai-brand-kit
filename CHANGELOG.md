# Changelog

All notable changes to the brand kit. Versions follow semantic versioning: patch for fixes that change no token value, minor for new tokens or changed values, major for renamed or removed tokens or a changed logo. Pin by tag (`v1.0.0`) or by major (`v1`).

## [Unreleased]

### Fixed

- `scripts/vendor.py`: leave files that only embed a kit file, such as built HTML pages, unchanged. Release updates replaced them with the stylesheet.

## [1.0.2] - 2026-12-20

### Added

- `scripts/enforce_rollout.py`: dry-run-by-default readiness report for moving each adopting repository from warn to enforce mode under decision 0005 (30 days in warn mode, adoption issue closed, no errors in enforce mode). It can open "switch to enforce" pull requests and then add `brand-check` as a required check to public repositories' rulesets ([#22](https://github.com/Pick-Your-AI/pick-your-ai-brand-kit/issues/22), [#35](https://github.com/Pick-Your-AI/pick-your-ai-brand-kit/pull/35)).
- `pick-your-ai-asset-discovery` in `adopters.json`: its dashboard vendors `tokens.css` and `fonts.css`, so releases open pin-bump pull requests there too ([#37](https://github.com/Pick-Your-AI/pick-your-ai-brand-kit/pull/37)).
- `CONTRIBUTING.md`: repository contribution guide ([#52](https://github.com/Pick-Your-AI/pick-your-ai-brand-kit/pull/52)).
- `graphics/team-avatars/`: archived public GitHub team avatars and manifest ([#54](https://github.com/Pick-Your-AI/pick-your-ai-brand-kit/pull/54)).
- Quiet specialist reviews and final merge review workflows and scripts (`.github/workflows/pullfrog-routine.yml`, `.github/workflows/pullfrog-final.yml`, `.github/scripts/pullfrog_{context,routine,final}.py`) ([#59](https://github.com/Pick-Your-AI/pick-your-ai-brand-kit/pull/59)).

### Changed

- `.github/workflows/release.yml`: cover every kit vendor in releases, move pin-bump branches to `contrib/brand-kit/v$VERSION`, and fail visibly when updater App credentials are missing ([#37](https://github.com/Pick-Your-AI/pick-your-ai-brand-kit/pull/37)); migrate `actions/create-github-app-token` to v3.4.0 (Node.js 24) ([#36](https://github.com/Pick-Your-AI/pick-your-ai-brand-kit/pull/36)); add `timeout-minutes: 10` to the `release`, `pin-bump-credential`, and `pin-bump` jobs ([#50](https://github.com/Pick-Your-AI/pick-your-ai-brand-kit/issues/50)).
- `.github/workflows/kit-check.yml` and `.github/workflows/brand-check.yml`: add concurrency, job timeouts, and pip caching ([#48](https://github.com/Pick-Your-AI/pick-your-ai-brand-kit/pull/48)).
- `.github/workflows/pullfrog.yml`: pin workflow actions to full commit SHAs ([#53](https://github.com/Pick-Your-AI/pick-your-ai-brand-kit/pull/53)).
- `AGENTS.md`: link the published escalation route ([#43](https://github.com/Pick-Your-AI/pick-your-ai-brand-kit/pull/43)).
- Showcase `README.md`, icon, banner, and card refreshed for Pick Your AI ([#49](https://github.com/Pick-Your-AI/pick-your-ai-brand-kit/pull/49)).

### Fixed

- `adopters.json` uses the current names of two renamed adopters, `pick-your-ai-knowledge-base` and `pick-your-ai-asset-discovery`, so release pin-bumps request App tokens for names that exist ([#45](https://github.com/Pick-Your-AI/pick-your-ai-brand-kit/pull/45)).
- `.gitattributes`: pin `*.svg` to `text eol=lf` so Windows checkouts with `core.autocrlf=true` preserve LF line endings and raw-byte SHA-256 checksums in `logo/checksums.txt` ([#44](https://github.com/Pick-Your-AI/pick-your-ai-brand-kit/issues/44), [#46](https://github.com/Pick-Your-AI/pick-your-ai-brand-kit/pull/46)). Existing Windows clones keep CRLF until refreshed with `git rm --cached -r . && git reset --hard`.
- `scripts/vendor.py`: contain kit source paths resolved from vendored file headers within the kit root and reject traversal, absolute paths, and symlinked components ([#47](https://github.com/Pick-Your-AI/pick-your-ai-brand-kit/pull/47)).
- `scripts/brand_check.py`: preserve leading dots in ignore and exception path globs ([#55](https://github.com/Pick-Your-AI/pick-your-ai-brand-kit/pull/55)).
- `scripts/brand_check.py`: ignore trailing GitHub issue numbers in `.test`/`.spec` test titles during colour checks ([#56](https://github.com/Pick-Your-AI/pick-your-ai-brand-kit/pull/56)).
- `scripts/brand_check.py`: apply file-type alpha position (ARGB for Android XML, RGBA for CSS) when evaluating colour exceptions and 4-digit hex tokens ([#57](https://github.com/Pick-Your-AI/pick-your-ai-brand-kit/pull/57)).
- `scripts/check_adopters.py`: flag private repositories listed by name in `adopters.json` without disclosing private repository names ([#58](https://github.com/Pick-Your-AI/pick-your-ai-brand-kit/pull/58)).

## [1.0.1] - 2026-12-10

### Added

- `brand-check` reads Apple Asset Catalog colours (`*.colorset/Contents.json`) in the `colour` check ([#32](https://github.com/Pick-Your-AI/pick-your-ai-brand-kit/pull/32), by @AIalliAI). Display P3 colours are converted to sRGB before they are compared with the palette. Extended-sRGB values outside 0-1 are clamped and reported, and plain integer components are read as 8-bit (`"1"` is 1/255, as Xcode writes them). Apple's legacy `generic-rgb` space is not read, because converting it needs Apple's gamma 1.8 profile.

### Changed

- Workflows run `actions/setup-python` v7.1.0 (Node.js 24) instead of v5.6.0. GitHub runs v5.6.0, a Node.js 20 action, on Node.js 24 with a deprecation warning, which showed up in every adopting repository's `brand-check` run.

## [1.0.0] - 2026-12-09

First release ([Program #1](https://github.com/Pick-Your-AI/pick-your-ai-brand-kit/issues/1)).

### Added

- Brand decisions 0001-0005: palette, logo and name, typography, themes and accessibility, enforcement (`decisions/`).
- Design tokens: `tokens/tokens.json` (source), generated `tokens/tokens.css` (light and dark themes following the system setting, overridable with `.light`/`.dark` or `data-theme`; reduced-motion and forced-colours support) and `tokens/tokens.flat.json`.
- Colour guidelines with generated palette, semantic token and contrast tables: 102 text/background pairs, all meeting WCAG 2.2 AA in both themes (lowest 4.51:1).
- Logo: the teal "P" mark (unchanged), single-colour versions, horizontal and stacked lockups for dark and light backgrounds, PNG exports and SHA-256 checksums.
- Fonts: Space Grotesk, DM Sans and IBM Plex Mono (SIL OFL 1.1) with `fonts/fonts.css` and metric-matched fallbacks.
- Guidelines: typography, name and usage, voice and tone (with words to avoid), boilerplate (24, 50 and 99 words), imagery.
- Reusable `brand-check` workflow and script (checks `colour`, `font`, `font-host`, `logo`, `tokens-pin`, `agents`; warn and enforce modes; per-repository `.brand-check.yml` with expiring exceptions), templates for adopting repositories, the kit's own CI, and a release workflow that opens pin-bump pull requests.
- `AGENTS.md`, `llms.txt`, `CODEOWNERS`.

### Based on

- The draft brand kit in `pick-your-ai-marketing` PR #1 by @lmvdz.
- The website's approved design (`pick-your-ai-website` `src/styles/mock.css`, `index.css`, `fonts.css`) and the organization assets in `Pick-Your-AI/.github` `assets/`.
