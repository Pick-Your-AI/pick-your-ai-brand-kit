# 0005 What CI enforces, how strictly, and how exceptions work

- **Status:** Accepted
- **Date:** 2026-12-09
- **Decision issue:** [#10](https://github.com/Pick-Your-AI/pick-your-ai-brand-kit/issues/10), part of the [decisions epic #2](https://github.com/Pick-Your-AI/pick-your-ai-brand-kit/issues/2)
- **Decided:** at the organization owner's request (CompleteDotTech) in the [brand kit program](https://github.com/Pick-Your-AI/pick-your-ai-brand-kit/issues/1); drafted by Claude. Supersede through a new Decision issue.

## Context

Nothing stops drift today: styles are copied by hand and the copies age (the leaderboard still pins a website revision from October). The kit publishes a reusable `brand-check` workflow ([#20](https://github.com/Pick-Your-AI/pick-your-ai-brand-kit/issues/20)) that every repository calls. This record sets what it checks, when it blocks, where it runs and how a project asks for an exception.

## Decision

### Checks

| Check id | Flags | Looks in |
| --- | --- | --- |
| `colour` | A colour literal (hex, `rgb()`, `hsl()`, or a named colour in a colour property) whose RGB value is not in the kit's palette. Alpha is ignored, so `#69e5bd55` passes. `transparent`, `currentColor`, `inherit` and CSS system colours always pass. | CSS, SCSS, Less, HTML, SVG, Vue, Svelte, Astro; quoted strings in JS and TS |
| `font` | A `font-family` (or `font` shorthand, or SVG `font-family`) naming a family outside Space Grotesk, DM Sans, IBM Plex Mono, their `Fallback` faces and generic or system families | Same as `colour` |
| `font-host` | A request to a third-party font service (Google Fonts, Adobe Fonts, Bunny Fonts, Fontshare, Font Awesome kits, font files on jsDelivr/unpkg/cdnjs) or an `@font-face` loading from another origin | All text files |
| `logo` | A logo-like file (`favicon.*`, or a name containing `logo`, `logomark`, `wordmark`, `lockup` or `brand-mark`) whose SHA-256 is not one of the kit's current logo files, or that matches a retired one | SVG, PNG, ICO, WebP |
| `tokens-pin` | A vendored kit file (its header names `pick-your-ai-brand-kit vX.Y.Z`) older than the kit release running the check; and, in repositories with stylesheets, no vendored `tokens.css` at all | All text files |
| `agents` | No `AGENTS.md` at the root, or no "Brand and styling" section linking to this repository | `AGENTS.md` |

Each finding names the file and line, the value, the nearest palette colour and its token where that applies, and how to fix it.

### Strictness

- `mode: warn` writes annotations and a job summary and **never fails** the job.
- `mode: enforce` fails the job on any finding, with one exception: `tokens-pin` warns while the vendored copy is on the same major version as the kit and fails only when it is a major version behind.
- Every repository starts in `warn` mode.

### Warning period

For each repository, the warning period starts when `brand-check` merges in warn mode. It lasts **at least 30 days** and ends only when both hold:

1. that repository's adoption issue under [.github#53](https://github.com/Pick-Your-AI/.github/issues/53) is closed, and
2. a run in `enforce` mode passes (allowlisted findings excluded).

The repository then switches its caller to `mode: enforce`. Once every repository in scope runs in enforce mode, an organization owner adds `brand-check / brand-check` as a required status check through an organization ruleset targeting those repositories ([#22](https://github.com/Pick-Your-AI/pick-your-ai-brand-kit/issues/22)).

### Scope

- **All six checks:** repositories that ship interfaces, pages or images: `pick-your-ai-website`, `pick-your-ai-leaderboard`, `pick-your-ai-voice-builder`, `pick-your-ai-marketing`, `.github` and `internal-discussion`, plus any repository the audit in [.github#55](https://github.com/Pick-Your-AI/.github/issues/55) adds (candidates: `pick-your-ai-android`, `pick-your-ai-apple`, `Knowledge-Base`, `pick-your-ai-education`, `pick-your-ai-volunteers`, `cert.complete.tech`).
- **`agents` only:** every other repository. They carry the AGENTS.md section ([#25](https://github.com/Pick-Your-AI/pick-your-ai-brand-kit/issues/25)) and the check keeps it there.
- **Ignored by default:** `.git`, dependency folders (`node_modules`, `vendor`, `third_party`), build output (`dist`, `build`, `out`, `coverage`, `.next`), minified files and source maps, test fixtures and snapshots (`**/fixtures/**`, `**/__snapshots__/**`, `**/snapshots/**`, `**/baselines/**`), vendored research contracts (`contracts/**`) and the kit checkout itself (`.brand-kit/**`). A repository adds its own ignores (for example historical meeting records or a design reference kept verbatim) in `.brand-check.yml`, each with a comment saying why.

### Exceptions

Exceptions live in the repository's own `.brand-check.yml`:

```yaml
allow:
  - check: colour
    paths: ["src/styles/mock.css"]
    values: ["#21113b"]          # or ["*"] for every value of this check in these paths
    reason: Demo banner colour from the approved mock, moving to --color-preview-bg
    issue: https://github.com/Pick-Your-AI/pick-your-ai-website/issues/394
    approved_by: "@login"
    expires: 2027-03-31
```

- Every entry needs a `reason`, an `issue` link, `approved_by` and an `expires` date **no more than 180 days** after it is added. An entry without them is itself a finding.
- An expired entry stops applying: its findings come back (and fail in enforce mode).
- Approvers are the CODEOWNERS of `.brand-check.yml` in that repository: its lead maintainers plus the brand kit owners. Each adopting repository adds that CODEOWNERS line with its first brand-check PR.
- An exception never covers `font-host`; third-party font requests have no allowed form.

### Pinning

Callers reference the reusable workflow by major tag (`@v1`) and pass the same ref as `kit-ref`. Vendored copies of `tokens.css` and `fonts.css` keep their generated header, which is how `tokens-pin` finds them. When the kit releases, its release workflow opens a pull request in each adopting repository with the new files and changelog ([#23](https://github.com/Pick-Your-AI/pick-your-ai-brand-kit/issues/23)).

## Consequences

- The first warn-mode runs show each repository's backlog. The website's approved mock alone hard-codes about 490 distinct colours, most of them one-off tints; its adoption issue decides how to bring them onto tokens (for example `color-mix()` over a token) or into time-limited exceptions.
- Repositories outside the full scope only need the AGENTS.md section.
- Required status, the organization ruleset and the GitHub App behind the pin-bump pull requests are organization owner actions; this record defines them but does not perform them.
