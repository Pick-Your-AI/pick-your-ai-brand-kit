# Glossary — `Pick-Your-AI/pick-your-ai-brand-kit`

Provisional repository-specific terms used by this brand kit, mapped to draft `term.*` identifiers and `upper.*` ontology classes pending owner reconciliation with [Pick-Your-AI/pick-your-ai-knowledge-base#148](https://github.com/Pick-Your-AI/pick-your-ai-knowledge-base/pull/148). Authoritative definitions live once in the cited files.

| Term | Provisional `id` | Provisional `upper` | Summary | Authoritative cite |
| --- | --- | --- | --- | --- |
| design token | `term.brand_kit.design_token` | `upper.Measurement` | A named value with a unit (`hex`, `px`, `em`, `ms`) under a theme condition (`light` or `dark`), sourced from W3C DTCG JSON. | [`tokens/README.md`](tokens/README.md), [`tokens/tokens.json`](tokens/tokens.json) |
| role | `term.brand_kit.role` | `upper.Classification` | A closed scheme that types tokens by the job they do (`bg`, `surface`, `text`, `border`, `accent`, `status`; `display`, `body`, `mono`). | [`colours.md`](colours.md), [`typography.md`](typography.md), [`AGENTS.md`](AGENTS.md) |
| adopter | `term.brand_kit.adopter` | `upper.Artifact` | A repository named by stable ID or public name in `adopters.json` that vendors kit files and receives pin-bump pull requests on each release. | [`adopters.json`](adopters.json), [`decisions/0005-enforcement.md`](decisions/0005-enforcement.md) |
| vendored copy | `term.brand_kit.vendored_copy` | `upper.Document` | A versioned copy of a kit file whose first-line header records the release tag that `tokens-pin` checks. | [`AGENTS.md`](AGENTS.md), [`tokens/README.md`](tokens/README.md) |
| warn/enforce mode | `term.brand_kit.check_mode` | `upper.Status` | A closed two-value strictness mode (`warn` or `enforce`) for `brand-check` enforcement. | [`decisions/0005-enforcement.md`](decisions/0005-enforcement.md), [`scripts/brand_check.py`](scripts/brand_check.py) |
| exception | `term.brand_kit.exception` | `upper.Rule` | A time-limited, approved permission in `.brand-check.yml` requiring `reason`, `issue`, `approved_by`, and `expires` within 180 days. | [`decisions/0005-enforcement.md`](decisions/0005-enforcement.md), [`templates/brand-check.yml`](templates/brand-check.yml) |
| brand kit | `term.brand_kit.kit` | `upper.Artifact` | The single source for how Pick Your AI looks and sounds (tokens, fonts, logos, guidelines, decisions, and enforcement checks); distinct from `term.marketing.brand_kit`. | [`README.md`](README.md), [`AGENTS.md`](AGENTS.md) |
