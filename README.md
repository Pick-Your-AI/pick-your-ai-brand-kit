<!-- showcase:banner:start -->
<p align="center">
  <img src="docs/images/banner.png" alt="pick-your-ai-brand-kit by Pick Your AI" width="100%">
</p>
<!-- showcase:banner:end -->

<!-- showcase:nav:start -->
**Pick Your AI** · [All repositories](https://github.com/Pick-Your-AI) · [Contributing](https://github.com/Pick-Your-AI/.github/blob/main/CONTRIBUTING.md) · [Security](https://github.com/Pick-Your-AI/.github/blob/main/SECURITY.md)
<!-- showcase:nav:end -->

<div align="center">

# Pick Your AI Brand Kit

<!-- showcase:badges:start -->
![Language Python](https://img.shields.io/badge/language-Python-115E59)
![Type Library](https://img.shields.io/badge/type-Library-0F766E)
![License MIT](https://img.shields.io/badge/license-MIT-115E59)
<!-- showcase:badges:end -->

<!-- showcase:tagline:start -->
<!-- showcase:tagline:generated sha256=2e77a687d9196b5181e465a161e44e3c663fa907bb284bced12506e177b32a4b -->
**Build and validate Pick Your AI design tokens, logos, self-hosted fonts, brand guidelines, and CI checks.**
<!-- showcase:tagline:end -->

</div>

---

## About

The single source for how Pick Your AI looks and sounds: logo, colours, type, voice, image rules, the shared design tokens every project imports, and the CI check that keeps projects in line with them.

**Current release: [v1.0.2](CHANGELOG.md).** Decided in [`decisions/`](decisions/README.md), tracked in the [Program issue](https://github.com/Pick-Your-AI/pick-your-ai-brand-kit/issues/1).

> [!NOTE]
> Pick Your AI is a volunteer project that is being set up as a non-profit. Any new colour, font, logo variant, or rule change starts as a Decision issue in this repository rather than a local edit in an adopting project ([decisions/README.md](decisions/README.md#changing-a-decision)).

### In One Minute

- **Colours:** navy and mint interfaces in light and dark, from the `--color-*` tokens. The teal tile with the amber dot is the logo. Amber in an interface means "unknown" or "warning"; violet means synthetic data. ([colours.md](colours.md))
- **Type:** Space Grotesk for display, DM Sans for text, IBM Plex Mono for labels and figures, always self-hosted. ([typography.md](typography.md))
- **Name:** **Pick Your AI**. Not "PickYour.AI". ([name-and-usage.md](name-and-usage.md))
- **Accessibility:** WCAG 2.2 AA in both themes (102 text/background pairs verified by `check_kit.py`), visible focus, never colour alone. ([0004](decisions/0004-themes-and-accessibility.md))

### What Is Here

| Path | Contents |
| --- | --- |
| [`decisions/`](decisions/README.md) | The recorded brand decisions (`0001`–`0005`), each linked to its Decision issue |
| [`tokens/`](tokens/README.md) | `tokens.json` (source of truth), generated `tokens.css` and `tokens.flat.json`, naming and mapping tables |
| [`logo/`](logo/README.md) | The mark, lockups, single-colour versions, PNG exports, checksums, clear-space and misuse rules |
| [`fonts/`](fonts/README.md) | Self-hostable font files with their SIL OFL 1.1 licences, and `fonts.css` |
| [`colours.md`](colours.md), [`typography.md`](typography.md), [`voice-and-tone.md`](voice-and-tone.md), [`name-and-usage.md`](name-and-usage.md), [`boilerplate.md`](boilerplate.md), [`imagery.md`](imagery.md) | Authoritative brand guidelines |
| [`graphics/`](graphics/README.md) | Small brand graphics that are not logos |
| [`.github/workflows/brand-check.yml`](.github/workflows/brand-check.yml) | Reusable workflow other repositories call to check they follow the kit |
| [`templates/`](templates/) | The `AGENTS.md` brand section, the caller workflow, and an example `.brand-check.yml` |
| [`scripts/`](scripts/) | Token build, logo build, kit self-check, `brand-check`, vendoring, adopter check, and enforce-rollout tools (Python 3, standard library plus PyYAML) |
| [`AGENTS.md`](AGENTS.md) | How agents and contributors use, verify, and change the kit |
| [`llms.txt`](llms.txt), [`CHANGELOG.md`](CHANGELOG.md) | Compact agent index and release history (v1.0.0, v1.0.1, v1.0.2) |

## Install

Scripts require Python 3 and PyYAML (`scripts/requirements.txt`). Logo regeneration additionally requires `scripts/requirements-logo.txt` and `rsvg-convert`:

```sh
pip install -r scripts/requirements.txt
# Optional: only needed to regenerate files in logo/ via scripts/build_logo.py
pip install -r scripts/requirements-logo.txt
```

## Quick Start

To adopt the brand kit in a Pick Your AI repository:

1. **Tokens.** Copy `tokens/tokens.css` from a release tag into your project, keep its header line, import it first, and map your variables onto the `--color-*` tokens ([tokens/README.md](tokens/README.md)).
2. **Fonts.** Copy `fonts/` and import `fonts/fonts.css` ([fonts/README.md](fonts/README.md)).
3. **Logo.** Copy the files you need from `logo/` unchanged.
4. **AGENTS.md.** Add the [Brand and styling section](templates/AGENTS-section.md).
5. **CI.** Add [`templates/brand-check-caller.yml`](templates/brand-check-caller.yml) as `.github/workflows/brand-check.yml`, in `warn` mode first. Add a `.brand-check.yml` if you need ignores or time-limited exceptions ([example](templates/brand-check.yml)).

With this repository checked out next to yours:

```sh
python ../pick-your-ai-brand-kit/scripts/vendor.py --repo . --init-tokens src/styles/brand --init-fonts public/fonts
python ../pick-your-ai-brand-kit/scripts/brand_check.py --repo .
```

## Usage

```mermaid
flowchart LR
    A["tokens/tokens.json"] --> B["scripts/build_tokens.py"]
    B --> C["tokens.css + tokens.flat.json + colours.md"]
    C --> D["scripts/vendor.py"]
    D --> E["Adopting repositories"]
    E --> F["scripts/brand_check.py (warn -> enforce)"]
```

### Scripts

| Script | Purpose |
| --- | --- |
| `scripts/build_tokens.py` | Validate `tokens/tokens.json` and regenerate `tokens.css`, `tokens.flat.json`, and `colours.md` (`--check` verifies no drift) |
| `scripts/build_logo.py` | Regenerate lockups and PNG exports from `logo/favicon.svg` and Space Grotesk outlines (`logo/checksums.txt`) |
| `scripts/vendor.py` | Copy or update pinned kit files (`tokens.css`, `fonts/`) in an adopting repository |
| `scripts/brand_check.py` | Run the six decision `0005` checks (`colour`, `font`, `font-host`, `logo`, `tokens-pin`, `agents`), including CSS/HTML/SVG/JS/TS, Android XML, and Apple `.colorset/Contents.json` |
| `scripts/check_kit.py` | Repository self-check (tokens, WCAG contrast pairs, logo checksums, internal links/anchors, fonts, version, and `AGENTS.md` parity) |
| `scripts/check_adopters.py` | Validate `adopters.json` and produce the release pin-bump matrix |
| `scripts/enforce_rollout.py` | Dry-run-by-default readiness check for moving adopting repositories from `warn` to `enforce` mode |

### Local Verification

Run the same checks that `.github/workflows/kit-check.yml` enforces on every pull request:

```sh
python scripts/build_tokens.py --check
python scripts/check_kit.py
python scripts/check_adopters.py
python -m unittest discover -s tests -v
python scripts/brand_check.py --repo . --mode enforce
```

## Notes

### Related

- Adoption across projects: [Pick-Your-AI/.github#53](https://github.com/Pick-Your-AI/.github/issues/53)
- Earlier draft kit this builds on: [pick-your-ai-marketing PR #1](https://github.com/Pick-Your-AI/pick-your-ai-marketing/pull/1) (`brand-kit/`, by @lmvdz)
- Generated repository icon provenance: [`assets/PROMPTS.md`](assets/PROMPTS.md)

## License

Code, documentation and design tokens: [MIT](LICENSE) (see [NOTICE](NOTICE)). The Pick Your AI name, the mark and the lockups are **not** covered by the MIT licence; see [Use of the name and logo](logo/README.md#use-of-the-name-and-logo). Fonts: SIL Open Font License 1.1 ([`fonts/`](fonts/README.md)).
