"""Copy or update brand kit files in another repository.

Update mode (default) finds files that start with the kit header
(`/*! pick-your-ai-brand-kit vX.Y.Z | tokens/tokens.css | ...`) and replaces each with
this kit checkout's version. A file that only embeds a kit file, such as a built HTML
page, is reported and left unchanged. When fonts/fonts.css is replaced, the font files next to it
are refreshed too. Logo files whose checksum is listed in logo/retired-checksums.txt are
replaced by the current file of the same name. On a new major version, callers of the
reusable workflow (`brand-check.yml@vN`, `kit-ref: vN`) move to the new major.

Init mode copies the files into a project for the first time.

Usage:
  python vendor.py --repo PATH [--kit PATH] [--dry-run]
  python vendor.py --repo PATH --init-tokens DIR [--init-fonts DIR]

The release workflow runs update mode in every repository listed in adopters.json.
"""

from __future__ import annotations

import argparse
import hashlib
import re
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import brand_check  # noqa: E402
import kitlib  # noqa: E402

FONT_FILES = ("space-grotesk-var.woff2", "dm-sans-var.woff2", "ibm-plex-mono-400.woff2", "ibm-plex-mono-600.woff2")
FONT_LICENCES = ("OFL-SpaceGrotesk.txt", "OFL-DMSans.txt", "OFL-IBMPlexMono.txt")
WORKFLOW_RE = re.compile(r"(pick-your-ai-brand-kit/\.github/workflows/brand-check\.yml@)v(\d+)\b")
KIT_REF_RE = re.compile(r"(kit-ref:\s*)v(\d+)\b")
KIT_COPY_RE = re.compile(r"\ufeff?\s*/\*!?\s*" + brand_check.HEADER_RE.pattern)


class Vendor:
    def __init__(self, repo: Path, kit: Path, dry_run: bool) -> None:
        self.repo, self.kit, self.dry_run = repo, kit, dry_run
        self.version = kitlib.kit_version(kitlib.load_tokens(kit / "tokens" / "tokens.json"))
        self.major = int(self.version.split(".")[0])
        self.changed: list[str] = []

    def copy(self, source: Path, target: Path) -> None:
        if target.exists() and target.read_bytes() == source.read_bytes():
            return
        self.changed.append(str(target.relative_to(self.repo)))
        if not self.dry_run:
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(source, target)

    def write(self, target: Path, text: str) -> None:
        if target.read_text(encoding="utf-8") == text:
            return
        self.changed.append(str(target.relative_to(self.repo)))
        if not self.dry_run:
            target.write_text(text, encoding="utf-8")

    def update(self) -> None:
        retired = brand_check.Kit._checksums(self.kit / "logo" / "retired-checksums.txt")
        for rel in brand_check.list_files(self.repo):
            if rel.startswith((".git/", ".brand-kit/")) or "/node_modules/" in f"/{rel}":
                continue
            path = self.repo / rel
            if not path.is_file():
                continue
            if path.suffix in (".css", ".scss", ".less", ".html"):
                self.update_vendored(path)
            if path.suffix.lower() in brand_check.LOGO_EXT and retired:
                digest = hashlib.sha256(path.read_bytes()).hexdigest()
                if digest in retired:
                    replacement = self.kit / "logo" / retired[digest]
                    if replacement.exists():
                        self.copy(replacement, path)
            if rel.startswith(".github/workflows/") and path.suffix in (".yml", ".yaml"):
                self.update_workflow(path)

    def _resolve_kit_source(self, kind: str) -> Path | None:
        kind_path = Path(kind)
        if not kind or not kind_path.parts or kind_path.is_absolute() or ".." in kind_path.parts:
            return None
        kit_root = self.kit.resolve()
        candidate = self.kit
        for part in kind_path.parts:
            candidate = candidate / part
            # Reject every symlinked component (even inside the kit); the kit ships no symlinks.
            if candidate.is_symlink():
                return None
        source = candidate.resolve()
        if not source.is_relative_to(kit_root):
            return None
        return source

    def update_vendored(self, path: Path) -> None:
        try:
            text = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            return
        match = brand_check.HEADER_RE.search("\n".join(text.splitlines()[:3]))
        if not match:
            return
        # Only a copy of a kit file starts with the header. A page that embeds one has its own content.
        if not KIT_COPY_RE.match(text):
            print(f"warning: {path.relative_to(self.repo)} embeds {match.group(4)}; rebuild it instead", file=sys.stderr)
            return
        kind = match.group(4)
        source = self._resolve_kit_source(kind)
        if source is None:
            print(f"warning: {path.relative_to(self.repo)} names unsafe path {kind}", file=sys.stderr)
            return
        if not source.is_file():
            print(f"warning: {path.relative_to(self.repo)} names {kind}, which this kit does not ship", file=sys.stderr)
            return
        self.copy(source, path)
        if kind == "fonts/fonts.css":
            for name in FONT_FILES + FONT_LICENCES:
                if (path.parent / name).exists():
                    self.copy(self.kit / "fonts" / name, path.parent / name)

    def update_workflow(self, path: Path) -> None:
        text = path.read_text(encoding="utf-8")
        new = WORKFLOW_RE.sub(lambda m: f"{m.group(1)}v{max(int(m.group(2)), self.major)}", text)
        if "pick-your-ai-brand-kit/.github/workflows/brand-check.yml" in new:
            new = KIT_REF_RE.sub(lambda m: f"{m.group(1)}v{max(int(m.group(2)), self.major)}", new)
        self.write(path, new)

    def init(self, tokens_dir: str | None, fonts_dir: str | None) -> None:
        if tokens_dir:
            self.copy(self.kit / "tokens" / "tokens.css", self.repo / tokens_dir / "tokens.css")
        if fonts_dir:
            self.copy(self.kit / "fonts" / "fonts.css", self.repo / fonts_dir / "fonts.css")
            for name in FONT_FILES + FONT_LICENCES:
                self.copy(self.kit / "fonts" / name, self.repo / fonts_dir / name)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--repo", required=True, help="repository to update")
    parser.add_argument("--kit", default=str(kitlib.KIT_ROOT), help="brand kit checkout to copy from")
    parser.add_argument("--init-tokens", metavar="DIR", help="copy tokens.css into DIR (first adoption)")
    parser.add_argument("--init-fonts", metavar="DIR", help="copy fonts.css, the font files and licences into DIR")
    parser.add_argument("--dry-run", action="store_true", help="list what would change")
    args = parser.parse_args()
    vendor = Vendor(Path(args.repo).resolve(), Path(args.kit).resolve(), args.dry_run)
    if args.init_tokens or args.init_fonts:
        vendor.init(args.init_tokens, args.init_fonts)
    else:
        vendor.update()
    verb = "would change" if args.dry_run else "changed"
    print(f"brand kit v{vendor.version}: {verb} {len(vendor.changed)} file(s)")
    for name in vendor.changed:
        print(f"  {name}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
