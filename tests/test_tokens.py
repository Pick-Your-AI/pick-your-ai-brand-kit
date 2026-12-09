"""Token validation, contrast maths and CSS generation (issue #17, #19)."""

from __future__ import annotations

import copy
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import build_tokens  # noqa: E402
import kitlib  # noqa: E402


class TokensTest(unittest.TestCase):
    def setUp(self) -> None:
        self.tokens = kitlib.load_tokens()

    def test_real_tokens_validate(self) -> None:
        self.assertEqual(kitlib.validate(self.tokens), [])

    def test_every_contrast_pair_meets_its_floor(self) -> None:
        rows = kitlib.contrast_rows(self.tokens)
        self.assertGreater(len(rows), 90)
        failures = [f"{r['theme']} {r['fg']} on {r['bg']} {r['ratio']:.2f}" for r in rows if not r["pass"]]
        self.assertEqual(failures, [])

    def test_contrast_maths(self) -> None:
        self.assertAlmostEqual(kitlib.contrast("#ffffff", "#000000"), 21.0, places=2)
        self.assertAlmostEqual(kitlib.contrast("#ffffff", "#0f766e"), 5.47, places=2)
        self.assertEqual(kitlib.contrast("#777777", "#777777"), 1.0)
        self.assertLess(kitlib.delta_e("#55706c", "#52716e"), 2)
        self.assertAlmostEqual(kitlib.delta_e("#123456", "#123456"), 0.0)

    def broken(self, mutate) -> list[str]:
        tokens = copy.deepcopy(self.tokens)
        mutate(tokens)
        return kitlib.validate(tokens)

    def test_invalid_hex_is_reported(self) -> None:
        problems = self.broken(lambda t: t["palette"]["teal"]["700"].update({"$value": "teal"}))
        self.assertTrue(any("palette.teal.700" in p for p in problems))

    def test_broken_alias_and_cycle_are_reported(self) -> None:
        problems = self.broken(lambda t: t["theme"]["dark"]["color"]["bg"].update({"$value": "{palette.nope.1}"}))
        self.assertTrue(any("does not resolve" in p for p in problems))

        def cycle(t):
            t["palette"]["base"]["white"]["$value"] = "{palette.base.black}"
            t["palette"]["base"]["black"]["$value"] = "{palette.base.white}"

        self.assertTrue(any("cycle" in p for p in self.broken(cycle)))

    def test_theme_keys_must_match(self) -> None:
        problems = self.broken(lambda t: t["theme"]["light"]["color"].pop("accent"))
        self.assertIn("theme.light is missing color.accent", problems)

    def test_theme_colours_must_alias_the_palette(self) -> None:
        problems = self.broken(lambda t: t["theme"]["dark"]["color"]["bg"].update({"$value": "#080e16"}))
        self.assertTrue(any("must alias a palette colour" in p for p in problems))

    def test_contrast_failure_is_detected(self) -> None:
        tokens = copy.deepcopy(self.tokens)
        tokens["theme"]["light"]["color"]["text"]["$value"] = "{palette.frost.300}"
        failing = [r for r in kitlib.contrast_rows(tokens) if not r["pass"]]
        self.assertTrue(any(r["theme"] == "light" and r["fg"] == "color.text" for r in failing))

    def test_css_has_header_themes_and_preferences(self) -> None:
        css = build_tokens.build_css(self.tokens)
        version = kitlib.kit_version(self.tokens)
        self.assertTrue(css.startswith(f"/*! pick-your-ai-brand-kit v{version} | tokens/tokens.css |"))
        for selector in (
            ':root.dark,\n:root[data-theme="dark"],\n[data-theme="dark"] {',
            '@media (prefers-color-scheme: light) {\n  :root:not(.dark):not([data-theme="dark"]) {',
            ':root.light,\n:root[data-theme="light"],\n[data-theme="light"] {',
            "@media (prefers-reduced-motion: reduce)",
            "@media (forced-colors: active)",
        ):
            self.assertIn(selector, css)
        # Forced colours must outrank every theme selector (:root.light is 0,2,0; the system-light
        # block is 0,3,0; a nested [data-theme="dark"] is 0,1,0).
        self.assertIn("@media (forced-colors: active) {\n  :root:root:root:root,\n  [data-theme][data-theme] {", css)
        self.assertIn("--color-bg: #080e16;", css)
        self.assertIn("--color-bg: #f4f8f7;", css)
        self.assertIn('--font-body: "DM Sans", "DM Sans Fallback", system-ui, sans-serif;', css)
        self.assertNotIn("@import", css)

    def test_generated_files_are_current(self) -> None:
        self.assertEqual(build_tokens.build_css(self.tokens), build_tokens.CSS_PATH.read_text(encoding="utf-8"))
        self.assertEqual(build_tokens.build_flat(self.tokens), build_tokens.FLAT_PATH.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
