"""Self-check for the brand kit repository (run on every pull request).

Fails when:
  - tokens.json does not validate, a generated file is stale, or a contrast pair is below its floor
  - a logo file does not match logo/checksums.txt (or is missing from it)
  - an SVG in logo/ or graphics/ embeds raster images, scripts, event handlers or external references
  - a relative Markdown link or heading anchor is broken
  - font files or their licences are missing
  - the version in tokens.json, CHANGELOG.md and (with --release TAG) the tag disagree
  - AGENTS.md's "Brand and styling" section and templates/AGENTS-section.md differ

Usage:
  python scripts/check_kit.py
  python scripts/check_kit.py --release v1.2.3   also require the tag to match the kit version
"""

from __future__ import annotations

import argparse
import hashlib
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_tokens  # noqa: E402
import kitlib  # noqa: E402

ROOT = kitlib.KIT_ROOT
FONT_FILES = ("space-grotesk-var.woff2", "dm-sans-var.woff2", "ibm-plex-mono-400.woff2", "ibm-plex-mono-600.woff2")
FONT_LICENCES = ("OFL-SpaceGrotesk.txt", "OFL-DMSans.txt", "OFL-IBMPlexMono.txt")
UNSAFE_SVG = (
    (re.compile(r"<script\b", re.I), "contains a <script> element"),
    (re.compile(r"\son[a-z]+\s*=", re.I), "contains an event handler attribute"),
    (re.compile(r"<foreignObject\b", re.I), "contains <foreignObject>"),
    (re.compile(r"<image\b", re.I), "embeds an <image> (raster)"),
    (re.compile(r"data:image/", re.I), "embeds a data: image"),
    (re.compile(r"(?:xlink:)?href\s*=\s*[\"'](?!#)", re.I), "references an external resource"),
    (re.compile(r"@import|url\(\s*['\"]?(?:https?:)?//", re.I), "loads an external stylesheet or resource"),
)
LINK_RE = re.compile(r"(?<!!)\[[^\]]*\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)|!\[[^\]]*\]\(([^)\s]+)\)")
CHANGELOG_RE = re.compile(r"^## \[(\d+\.\d+\.\d+)\]", re.M)


def tracked_files() -> list[Path]:
    try:
        out = subprocess.run(["git", "-C", str(ROOT), "ls-files", "-z"], check=True, capture_output=True).stdout
        files = [ROOT / f for f in out.decode().split("\0") if f]
        untracked = subprocess.run(
            ["git", "-C", str(ROOT), "ls-files", "-z", "--others", "--exclude-standard"], check=True, capture_output=True
        ).stdout
        files += [ROOT / f for f in untracked.decode().split("\0") if f]
        return [f for f in files if f.exists()]
    except (OSError, subprocess.CalledProcessError):
        return [p for p in ROOT.rglob("*") if p.is_file() and ".git" not in p.parts]


def check_tokens() -> list[str]:
    tokens = kitlib.load_tokens()
    problems = [f"tokens.json: {p}" for p in kitlib.validate(tokens)]
    if problems:
        return problems
    for row in kitlib.contrast_rows(tokens):
        if not row["pass"]:
            problems.append(
                f"contrast: {row['theme']} {row['fg']} on {row['bg']} is {row['ratio']:.2f}:1, needs {row['min']:g}:1"
            )
    expected = {
        build_tokens.CSS_PATH: build_tokens.build_css(tokens),
        build_tokens.FLAT_PATH: build_tokens.build_flat(tokens),
        build_tokens.COLOURS_MD: build_tokens.build_colours_md(tokens, build_tokens.COLOURS_MD.read_text(encoding="utf-8")),
        build_tokens.FONTS_CSS: build_tokens.stamp_version(build_tokens.FONTS_CSS.read_text(encoding="utf-8"), kitlib.kit_version(tokens)),
    }
    for path, content in expected.items():
        if not path.exists() or path.read_text(encoding="utf-8") != content:
            problems.append(f"{path.relative_to(ROOT)} is out of date: run python scripts/build_tokens.py")
    return problems


def check_logo() -> list[str]:
    problems = []
    listed = {}
    checksums = ROOT / "logo" / "checksums.txt"
    for line in checksums.read_text(encoding="utf-8").splitlines():
        if line.strip() and not line.startswith("#"):
            digest, _, name = line.partition("  ")
            listed[name] = digest
    present = {
        p.relative_to(ROOT / "logo").as_posix(): p
        for p in (ROOT / "logo").rglob("*")
        if p.is_file() and p.name not in ("README.md", "checksums.txt", "retired-checksums.txt")
    }
    for name, path in present.items():
        if name not in listed:
            problems.append(f"logo/{name} is not in logo/checksums.txt (run python scripts/build_logo.py --checksums)")
        elif hashlib.sha256(path.read_bytes()).hexdigest() != listed[name]:
            problems.append(f"logo/{name} does not match its checksum: regenerate with scripts/build_logo.py, do not edit by hand")
    for name in listed:
        if name not in present:
            problems.append(f"logo/checksums.txt lists logo/{name}, which does not exist")
    for folder in ("logo", "graphics"):
        for svg in (ROOT / folder).rglob("*.svg"):
            text = svg.read_text(encoding="utf-8")
            for pattern, message in UNSAFE_SVG:
                if pattern.search(text):
                    problems.append(f"{svg.relative_to(ROOT)} {message}")
    return problems


def github_slug(heading: str, seen: dict[str, int]) -> str:
    text = re.sub(r"<[^>]+>", "", heading).strip().lower()
    text = re.sub(r"[`*_~]", "", text)
    text = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", text)
    slug = re.sub(r"[^\w\- ]", "", text, flags=re.UNICODE).replace(" ", "-")
    count = seen.get(slug, 0)
    seen[slug] = count + 1
    return slug if count == 0 else f"{slug}-{count}"


def anchors(path: Path) -> set[str]:
    seen: dict[str, int] = {}
    result = set()
    in_code = False
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.startswith("```"):
            in_code = not in_code
        if not in_code and re.match(r"^#{1,6}\s", line):
            result.add(github_slug(line.lstrip("#").strip(), seen))
    return result


def check_links(files: list[Path]) -> list[str]:
    problems = []
    for md in files:
        if md.suffix != ".md" or "fixtures" in md.parts:
            continue
        text = md.read_text(encoding="utf-8")
        text = re.sub(r"```.*?```", "", text, flags=re.DOTALL)
        text = re.sub(r"`[^`\n]*`", "", text)
        for match in LINK_RE.finditer(text):
            target = match.group(1) or match.group(2)
            if re.match(r"^[a-z][a-z0-9+.-]*:", target, re.I):
                continue
            path_part, _, anchor = target.partition("#")
            dest = md if not path_part else (md.parent / path_part).resolve()
            label = md.relative_to(ROOT)
            if path_part and not dest.exists():
                problems.append(f"{label}: broken link to {target}")
                continue
            if anchor and dest.suffix == ".md" and dest.is_file() and anchor not in anchors(dest):
                problems.append(f"{label}: no heading #{anchor} in {dest.relative_to(ROOT)}")
    return problems


def check_fonts() -> list[str]:
    problems = []
    for name in FONT_FILES + FONT_LICENCES:
        if not (ROOT / "fonts" / name).is_file():
            problems.append(f"fonts/{name} is missing")
    css = (ROOT / "fonts" / "fonts.css").read_text(encoding="utf-8")
    for name in FONT_FILES:
        if f'url("{name}")' not in css:
            problems.append(f"fonts/fonts.css does not reference {name}")
    return problems


def check_version(release: str | None) -> list[str]:
    version = kitlib.kit_version(kitlib.load_tokens())
    problems = []
    changelog = (ROOT / "CHANGELOG.md").read_text(encoding="utf-8")
    versions = CHANGELOG_RE.findall(changelog)
    if not versions:
        problems.append("CHANGELOG.md has no '## [x.y.z]' entries")
    elif versions[0] != version:
        problems.append(f"CHANGELOG.md's newest entry is {versions[0]} but tokens.json says {version}")
    if release is not None and release != f"v{version}":
        problems.append(f"tag {release} does not match the kit version v{version}")
    return problems


def section(text: str) -> str:
    match = re.search(r"^## Brand and styling\n.*?(?=^## |\Z)", text, re.M | re.S)
    return match.group(0).strip() if match else ""


def check_agents() -> list[str]:
    agents = (ROOT / "AGENTS.md").read_text(encoding="utf-8")
    template = (ROOT / "templates" / "AGENTS-section.md").read_text(encoding="utf-8")
    in_agents, in_template = section(agents), section(template)
    if not in_template:
        return ["templates/AGENTS-section.md has no '## Brand and styling' section"]
    if in_agents != in_template:
        return ["AGENTS.md's 'Brand and styling' section differs from templates/AGENTS-section.md; keep them identical"]
    return []


def release_notes(version: str) -> str:
    changelog = (ROOT / "CHANGELOG.md").read_text(encoding="utf-8")
    match = re.search(rf"^## \[{re.escape(version)}\][^\n]*\n(.*?)(?=^## \[|\Z)", changelog, re.M | re.S)
    return match.group(1).strip() if match else ""


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--release", help="tag being released, e.g. v1.0.0")
    parser.add_argument("--notes", metavar="VERSION", help="print the CHANGELOG section for VERSION and exit")
    args = parser.parse_args()
    if args.notes:
        notes = release_notes(args.notes)
        if not notes:
            print(f"no CHANGELOG entry for {args.notes}", file=sys.stderr)
            return 1
        print(notes)
        return 0

    files = tracked_files()
    problems = check_tokens() + check_logo() + check_links(files) + check_fonts() + check_version(args.release) + check_agents()
    for problem in problems:
        print(f"::error::{problem}" if "GITHUB_ACTIONS" in __import__("os").environ else problem, file=sys.stderr)
    print(f"kit self-check: {len(problems)} problem(s)")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
