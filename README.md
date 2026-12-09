# pick-your-ai-brand-kit

The single source for how Pick Your AI looks and sounds: logo, colours, type, voice, image rules, the shared design tokens every project imports, and the CI checks that keep projects in line with them.

**Status: being built.** Nothing here is final until the brand decisions are recorded. Track the work in the [Program issue](../../issues?q=is%3Aissue+type%3AProgram).

## What will live here

| Path | Contents |
|---|---|
| `decisions/` | Recorded brand decisions (palette, logo and wordmark, typography), each linked to its Decision issue |
| `logo/` | The mark, wordmark and lockups in SVG and PNG, with clear-space and misuse rules |
| `colours.md`, `typography.md`, `voice-and-tone.md`, `name-and-usage.md`, `imagery.md` | Human-readable guidelines |
| `tokens/` | Machine-readable design tokens (source of truth) and the generated `tokens.css`, versioned by release |
| `fonts/` | Self-hostable, licence-checked font files |
| `.github/workflows/brand-check.yml` | Reusable workflow other repos call to check they follow the kit |
| `AGENTS.md` | How agents and contributors should use the kit |

## Related

- Alignment across projects: [Pick-Your-AI/.github#53](https://github.com/Pick-Your-AI/.github/issues/53)
- Earlier draft kit this builds on: [pick-your-ai-marketing PR #1](https://github.com/Pick-Your-AI/pick-your-ai-marketing/pull/1) (`brand-kit/`)
