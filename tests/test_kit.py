"""The kit self-check passes on this repository and catches what it should (issue #19)."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import check_kit  # noqa: E402


class KitSelfCheckTest(unittest.TestCase):
    def test_repository_passes(self) -> None:
        files = check_kit.tracked_files()
        problems = (
            check_kit.check_tokens()
            + check_kit.check_logo()
            + check_kit.check_links(files)
            + check_kit.check_fonts()
            + check_kit.check_version(None)
            + check_kit.check_agents()
        )
        self.assertEqual(problems, [])

    def test_unsafe_svg_patterns(self) -> None:
        unsafe = {
            '<svg><script>alert(1)</script></svg>': "script",
            '<svg onload="x()"></svg>': "event handler",
            '<svg><image href="a.png"/></svg>': "image",
            '<svg><use href="https://example.org/a.svg#x"/></svg>': "external",
        }
        for svg, expected in unsafe.items():
            hits = [message for pattern, message in check_kit.UNSAFE_SVG if pattern.search(svg)]
            self.assertTrue(any(expected in m for m in hits), svg)
        safe = (ROOT / "logo" / "mark-mono-navy.svg").read_text(encoding="utf-8")
        self.assertEqual([m for p, m in check_kit.UNSAFE_SVG if p.search(safe)], [])

    def test_github_slugs(self) -> None:
        seen: dict[str, int] = {}
        self.assertEqual(check_kit.github_slug("Use of the name and logo", seen), "use-of-the-name-and-logo")
        self.assertEqual(check_kit.github_slug("0001 Palette", seen), "0001-palette")
        self.assertEqual(check_kit.github_slug("Use of the name and logo", seen), "use-of-the-name-and-logo-1")

    def test_release_tag_must_match(self) -> None:
        self.assertEqual(check_kit.check_version("v1.0.0") if check_kit.kitlib.kit_version(check_kit.kitlib.load_tokens()) == "1.0.0" else [], [])
        self.assertTrue(check_kit.check_version("v0.0.1"))

    def test_release_notes_come_from_the_changelog(self) -> None:
        version = check_kit.kitlib.kit_version(check_kit.kitlib.load_tokens())
        self.assertIn("### Added", check_kit.release_notes(version))

    def test_svg_gitattributes_pins_lf_under_autocrlf(self) -> None:
        import os
        from pathlib import Path
        import shutil
        import subprocess
        import tempfile

        root = Path(__file__).resolve().parent.parent
        env = {**os.environ, "GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_SYSTEM": os.devnull}
        svgs = subprocess.check_output(
            ["git", "ls-files", "*.svg"], cwd=root, env=env, text=True
        ).splitlines()
        self.assertTrue(any(p.startswith("logo/") for p in svgs))
        attrs = subprocess.check_output(
            ["git", "check-attr", "eol", "--", *svgs], cwd=root, env=env, text=True
        ).splitlines()
        for line in attrs:
            self.assertTrue(line.endswith(": eol: lf"), msg=f"Expected eol: lf, got: {line}")

        sample_rel = "logo/favicon.svg"
        original_bytes = (root / sample_rel).read_bytes()
        self.assertNotIn(b"\r\n", original_bytes)

        with tempfile.TemporaryDirectory() as tmpdir:
            repo_dir = Path(tmpdir) / "origin"
            clone_dir = Path(tmpdir) / "clone"
            repo_dir.mkdir()
            (repo_dir / "logo").mkdir()
            shutil.copy2(root / ".gitattributes", repo_dir / ".gitattributes")
            shutil.copy2(root / sample_rel, repo_dir / sample_rel)

            subprocess.run(["git", "init", "-q"], cwd=repo_dir, env=env, check=True)
            subprocess.run(
                ["git", "add", ".gitattributes", sample_rel], cwd=repo_dir, env=env, check=True
            )
            subprocess.run(
                [
                    "git",
                    "-c",
                    "user.name=Test",
                    "-c",
                    "user.email=test@example.com",
                    "-c",
                    "commit.gpgsign=false",
                    "commit",
                    "-q",
                    "-m",
                    "init",
                ],
                cwd=repo_dir,
                env=env,
                check=True,
            )
            subprocess.run(
                ["git", "-c", "core.autocrlf=true", "clone", "-q", str(repo_dir), str(clone_dir)],
                env=env,
                check=True,
            )
            cloned_bytes = (clone_dir / sample_rel).read_bytes()
            self.assertNotIn(b"\r\n", cloned_bytes)
            self.assertEqual(cloned_bytes, original_bytes)


if __name__ == "__main__":
    unittest.main()
