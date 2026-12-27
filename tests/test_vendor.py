"""Tests for scripts/vendor.py path containment and normal vendored updates."""

from __future__ import annotations

import io
import shutil
import sys
import tempfile
import unittest
from contextlib import redirect_stderr
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import vendor  # noqa: E402


class VendorPathContainmentTest(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp(prefix="brand-kit-vendor-test-"))
        self.kit = self.tmp / "kit"
        shutil.copytree(ROOT / "tokens", self.kit / "tokens")
        shutil.copytree(ROOT / "fonts", self.kit / "fonts")
        shutil.copytree(ROOT / "logo", self.kit / "logo")
        self.outside = self.tmp / "outside.css"
        self.outside.write_text("/* sensitive outside file */\n", encoding="utf-8")
        self.outside_dir = self.tmp / "outside_dir"
        self.outside_dir.mkdir()
        (self.outside_dir / "secret.css").write_text("/* outside dir file */\n", encoding="utf-8")
        self.repo = self.tmp / "repo"
        self.repo.mkdir()

    def tearDown(self) -> None:
        shutil.rmtree(self.tmp, ignore_errors=True)

    def _run_update_and_capture_stderr(self) -> tuple[vendor.Vendor, str]:
        updater = vendor.Vendor(self.repo, self.kit, dry_run=False)
        stderr = io.StringIO()
        with redirect_stderr(stderr):
            updater.update()
        return updater, stderr.getvalue()

    def test_rejects_parent_traversal_paths(self) -> None:
        for bad_kind in ("../outside.css", "tokens/../../outside.css"):
            css = self.repo / "src" / "traversal.css"
            css.parent.mkdir(parents=True, exist_ok=True)
            original = f"/*! pick-your-ai-brand-kit v0.1.0 | {bad_kind} | MIT */\n"
            css.write_text(original, encoding="utf-8")

            updater, err = self._run_update_and_capture_stderr()
            self.assertEqual(updater.changed, [])
            self.assertEqual(css.read_text(encoding="utf-8"), original)
            self.assertIn("unsafe path", err)

    def test_rejects_absolute_paths(self) -> None:
        css = self.repo / "src" / "abs.css"
        css.parent.mkdir(parents=True)
        bad = "/" + self.outside.relative_to(self.outside.anchor).as_posix()
        original = f"/*! pick-your-ai-brand-kit v0.1.0 | {bad} | MIT */\n"
        css.write_text(original, encoding="utf-8")

        updater, err = self._run_update_and_capture_stderr()
        self.assertEqual(updater.changed, [])
        self.assertEqual(css.read_text(encoding="utf-8"), original)
        self.assertIn("unsafe path", err)

    def test_rejects_symlink_leaf_and_parent_escapes(self) -> None:
        leaf_link = self.kit / "tokens" / "linked.css"
        dir_link = self.kit / "linked_dir"
        try:
            leaf_link.symlink_to(self.outside)
            dir_link.symlink_to(self.outside_dir)
        except OSError as exc:
            self.skipTest(f"symlinks unsupported in this environment: {exc}")

        for kind in ("tokens/linked.css", "linked_dir/secret.css"):
            css = self.repo / "src" / "symlink.css"
            css.parent.mkdir(parents=True, exist_ok=True)
            original = f"/*! pick-your-ai-brand-kit v0.1.0 | {kind} | MIT */\n"
            css.write_text(original, encoding="utf-8")

            updater, err = self._run_update_and_capture_stderr()
            self.assertEqual(updater.changed, [])
            self.assertEqual(css.read_text(encoding="utf-8"), original)
            self.assertIn("unsafe path", err)

    def test_leaves_documents_that_embed_a_kit_file(self) -> None:
        header = "/*! pick-your-ai-brand-kit v0.1.0 | tokens/tokens.css | MIT */"
        documents = {
            "page.html": f"<!DOCTYPE html>\n<html><head><style>{header}\n:root {{}}</style></head>\n<body>Text</body></html>\n",
            "bundle.css": f"@charset \"utf-8\";\n{header}\n.own-rule {{ margin: 0; }}\n",
            "note.css": f"/* pick-your-ai-brand-kit vendored below */\n{header}\n.own-rule {{ margin: 0; }}\n",
            "no-path.css": f"/* pick-your-ai-brand-kit v0.1.0 below */\n{header}\n.own-rule {{ margin: 0; }}\n",
        }
        for name, original in documents.items():
            (self.repo / name).write_text(original, encoding="utf-8")

        updater, err = self._run_update_and_capture_stderr()
        self.assertEqual(updater.changed, [])
        for name, original in documents.items():
            self.assertEqual((self.repo / name).read_text(encoding="utf-8"), original)
            self.assertIn(f"{name} embeds tokens/tokens.css", err)

    def test_updates_copies_with_a_bom_or_leading_blank_line(self) -> None:
        for prefix in ("\ufeff", "\n"):
            css = self.repo / "tokens.css"
            css.write_text(prefix + "/*! pick-your-ai-brand-kit v0.1.0 | tokens/tokens.css | MIT */\n", encoding="utf-8")
            updater, _ = self._run_update_and_capture_stderr()
            self.assertEqual(updater.changed, ["tokens.css"])

    def test_updates_normal_tokens_and_fonts_css(self) -> None:
        tokens = self.repo / "src" / "brand" / "tokens.css"
        tokens.parent.mkdir(parents=True)
        tokens.write_text("/*! pick-your-ai-brand-kit v0.1.0 | tokens/tokens.css | MIT */\n", encoding="utf-8")

        fonts_dir = self.repo / "public" / "fonts"
        fonts_dir.mkdir(parents=True)
        fonts_css = fonts_dir / "fonts.css"
        fonts_css.write_text("/*! pick-your-ai-brand-kit v0.1.0 | fonts/fonts.css | MIT */\n", encoding="utf-8")
        sibling_font = fonts_dir / vendor.FONT_FILES[0]
        sibling_font.write_bytes(b"stale-font-bytes")
        sibling_licence = fonts_dir / vendor.FONT_LICENCES[0]
        sibling_licence.write_bytes(b"stale-licence")

        updater, err = self._run_update_and_capture_stderr()
        self.assertEqual(err, "")
        self.assertEqual(tokens.read_bytes(), (self.kit / "tokens" / "tokens.css").read_bytes())
        self.assertEqual(fonts_css.read_bytes(), (self.kit / "fonts" / "fonts.css").read_bytes())
        self.assertEqual(sibling_font.read_bytes(), (self.kit / "fonts" / vendor.FONT_FILES[0]).read_bytes())
        self.assertEqual(sibling_licence.read_bytes(), (self.kit / "fonts" / vendor.FONT_LICENCES[0]).read_bytes())
        self.assertCountEqual(
            [Path(p).as_posix() for p in updater.changed],
            [
                Path("src/brand/tokens.css").as_posix(),
                Path("public/fonts/fonts.css").as_posix(),
                Path(f"public/fonts/{vendor.FONT_FILES[0]}").as_posix(),
                Path(f"public/fonts/{vendor.FONT_LICENCES[0]}").as_posix(),
            ],
        )


if __name__ == "__main__":
    unittest.main()
