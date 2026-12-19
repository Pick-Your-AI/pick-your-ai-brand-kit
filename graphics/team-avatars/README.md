# GitHub Team Avatars Archive

Archived copies of current GitHub team avatars for the `Pick-Your-AI` organization, retrieved on `2026-12-19` via the GitHub GraphQL API (`Team.avatarUrl(size: 512)` and `parentTeam`).

## Coverage

**Partial coverage:** this archive includes **84 of 137** enumerated organization teams.

- **Archived (`84`):** Teams approved for public hierarchy publication in [`Pick-Your-AI/.github`](https://github.com/Pick-Your-AI/.github) (`governance/organization-mapping.json`, `approved_public.teams`).
- **Withheld (`53`):** Organization teams not currently on the public hierarchy allowlist are withheld and are not named in this repository.
- **Inaccessible (`0`):** All 137 teams were enumerated cleanly; none were inaccessible.

## Layout and Manifest

Each archived team avatar is stored unmodified with its detected format extension at:

```text
graphics/team-avatars/<ancestor-slugs>/<team-slug>/avatar.<actual-format>
```

[`manifest.json`](manifest.json) records one entry per archived team (even when multiple teams share identical image bytes) with:

- `slug`, `name`, `parent_slug`, `ancestors`, and GitHub `visibility`
- `path` (repository-relative) and `relative_path` (relative to `graphics/team-avatars/`)
- Detected `format`, pixel `width`/`height`, `bytes`, and lowercase `sha256`
- `retrieval_date` / `retrieved_at` (UTC)
- `provenance`: verified retrieval source (`GitHub GraphQL Team.avatarUrl(size: 512)`) and observed CDN `http_last_modified` response header; `upload_date` and `author` are recorded as `unknown` where GitHub does not provide verified upload metadata. No credentials or signed URLs are stored.

## Ownership and Licensing

These files are archived current GitHub team avatars preserved unchanged for operational backup and reference. They are **not** MIT-licensed brand-kit marks (see [`NOTICE`](../../NOTICE)). Platform-themed avatars (such as stylized Android or iOS references) remain subject to their respective owners' rights.
