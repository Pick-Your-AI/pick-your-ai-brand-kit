# Brand decisions

Each file records one owner decision the brand kit depends on: the question, the options that were weighed, what was decided and what it means for each project. The kit's guidelines, design tokens and CI follow these records. If a guideline and a decision disagree, the decision wins until it is superseded.

| Record | Decision issue | Status |
| --- | --- | --- |
| [0001 Palette](0001-palette.md) | [#6](https://github.com/Pick-Your-AI/pick-your-ai-brand-kit/issues/6) | Accepted 2026-12-09 |
| [0002 Logo and name](0002-logo-and-name.md) | [#7](https://github.com/Pick-Your-AI/pick-your-ai-brand-kit/issues/7) | Accepted 2026-12-09 |
| [0003 Typography and font hosting](0003-typography.md) | [#8](https://github.com/Pick-Your-AI/pick-your-ai-brand-kit/issues/8) | Accepted 2026-12-09 |
| [0004 Themes and accessibility floor](0004-themes-and-accessibility.md) | [#9](https://github.com/Pick-Your-AI/pick-your-ai-brand-kit/issues/9) | Accepted 2026-12-09 |
| [0005 Enforcement](0005-enforcement.md) | [#10](https://github.com/Pick-Your-AI/pick-your-ai-brand-kit/issues/10) | Accepted 2026-12-09 |

## Changing a decision

1. Open a **Decision** issue in this repository that names the record it would change, lists the options with examples, and says which projects are affected.
2. Get sign-off from the program owners (see the [Program issue](https://github.com/Pick-Your-AI/pick-your-ai-brand-kit/issues/1)).
3. Add a new record (`NNNN-<topic>.md`) that supersedes the old one, and set the old record's status to `Superseded by NNNN`. Do not rewrite an accepted record; its history is part of the reason projects look the way they do.
4. Release the kit with the change. A change to colours, the logo or fonts is a minor release at least; removing or renaming a token is a major release.

Record format: Status, Date, Decision issue, Context, Options, Decision, Consequences.
