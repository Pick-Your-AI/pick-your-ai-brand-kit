# pick-your-ai-brand-kit

The single source for how Pick Your AI looks and sounds: logo, colours, type, voice, image rules, the shared design tokens every project imports, and the CI check that keeps projects in line with them.

**Current release: [v1.0.0](CHANGELOG.md).** Decided in [`decisions/`](decisions/README.md), tracked in the [Program issue](https://github.com/Pick-Your-AI/pick-your-ai-brand-kit/issues/1).

<p>
  <img src="logo/png/lockup-horizontal-on-light-64.png" alt="Pick Your AI" height="48">
</p>

## In one minute

- **Colours:** navy and mint interfaces in light and dark, from the `--color-*` tokens. The teal tile with the amber dot is the logo. Amber in an interface means "unknown" or "warning"; violet means synthetic data. ([colours.md](colours.md))
- **Type:** Space Grotesk for display, DM Sans for text, IBM Plex Mono for labels and figures, always self-hosted. ([typography.md](typography.md))
- **Name:** **Pick Your AI**. Not "PickYour.AI". ([name-and-usage.md](name-and-usage.md))
- **Accessibility:** WCAG 2.2 AA in both themes, visible focus, never colour alone. ([0004](decisions/0004-themes-and-accessibility.md))

## What is here

| Path | Contents |
| --- | --- |
| [`decisions/`](decisions/README.md) | The recorded brand decisions, each linked to its Decision issue |
| [`tokens/`](tokens/README.md) | `tokens.json` (source of truth), generated `tokens.css` and `tokens.flat.json`, naming and mapping tables |
| [`logo/`](logo/README.md) | The mark, lockups, single-colour versions, PNG exports, checksums, clear-space and misuse rules |
| [`fonts/`](fonts/README.md) | Self-hostable font files with their OFL licences, and `fonts.css` |
| [`colours.md`](colours.md), [`typography.md`](typography.md), [`voice-and-tone.md`](voice-and-tone.md), [`name-and-usage.md`](name-and-usage.md), [`boilerplate.md`](boilerplate.md), [`imagery.md`](imagery.md) | Guidelines |
| [`graphics/`](graphics/README.md) | Small brand graphics that are not logos |
| [`.github/workflows/brand-check.yml`](.github/workflows/brand-check.yml) | Reusable workflow other repositories call to check they follow the kit |
| [`templates/`](templates/) | The AGENTS.md section, the caller workflow and an example `.brand-check.yml` |
| [`scripts/`](scripts/) | Token build, logo build, kit self-check, brand-check and vendoring tools (Python 3, standard library plus PyYAML) |
| [`AGENTS.md`](AGENTS.md) | How agents and contributors use and change the kit |

## Adopting the kit in a project

1. **Tokens.** Copy `tokens/tokens.css` from a release tag into your project, keep its header line, import it first, and map your variables onto the `--color-*` tokens ([tokens/README.md](tokens/README.md)).
2. **Fonts.** Copy `fonts/` and import `fonts/fonts.css` ([fonts/README.md](fonts/README.md)).
3. **Logo.** Copy the files you need from `logo/` unchanged.
4. **AGENTS.md.** Add the [Brand and styling section](templates/AGENTS-section.md).
5. **CI.** Add [`templates/brand-check-caller.yml`](templates/brand-check-caller.yml) as `.github/workflows/brand-check.yml`, in `warn` mode first. Add a `.brand-check.yml` if you need ignores or exceptions ([example](templates/brand-check.yml)).

Or, with this repository checked out next to yours:

```sh
python ../pick-your-ai-brand-kit/scripts/vendor.py --repo . --init-tokens src/styles/brand --init-fonts public/fonts
python ../pick-your-ai-brand-kit/scripts/brand_check.py --repo .
```

## Licence

Code, documentation and design tokens: [MIT](LICENSE) (see [NOTICE](NOTICE)). The Pick Your AI name, the mark and the lockups are **not** covered by the MIT licence; see [Use of the name and logo](logo/README.md#use-of-the-name-and-logo). Fonts: SIL Open Font License 1.1 ([`fonts/`](fonts/README.md)).

## Related

- Adoption across projects: [Pick-Your-AI/.github#53](https://github.com/Pick-Your-AI/.github/issues/53)
- Earlier draft kit this builds on: [pick-your-ai-marketing PR #1](https://github.com/Pick-Your-AI/pick-your-ai-marketing/pull/1) (`brand-kit/`, by @lmvdz)
