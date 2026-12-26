"""brand-check against fixture repositories (issue #20)."""

from __future__ import annotations

import datetime as dt
import io
import json
import shutil
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import brand_check  # noqa: E402
import kitlib  # noqa: E402
import vendor  # noqa: E402

FIXTURES = ROOT / "tests" / "fixtures"
TODAY = dt.date(2026, 12, 9)


def copy_fixture(name: str) -> Path:
    target = Path(tempfile.mkdtemp(prefix=f"brand-check-{name}-")) / name
    shutil.copytree(FIXTURES / name, target)
    return target


class DirtyRepositoryTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.repo = copy_fixture("repo-dirty")
        cls.report = brand_check.run(cls.repo, ROOT, "enforce", None, today=TODAY)
        cls.active = [f for f in cls.report.findings if not f.allowed_by]

    @classmethod
    def tearDownClass(cls) -> None:
        shutil.rmtree(cls.repo.parent, ignore_errors=True)

    def values(self, check: str, path: str | None = None) -> set[str]:
        return {f.value for f in self.active if f.check == check and (path is None or f.path == path)}

    def test_off_palette_colours_are_found(self) -> None:
        self.assertEqual(self.values("colour", "src/styles.css"), {"#ff00ff", "rgb(1, 2, 3)", "red"})
        self.assertEqual(self.values("colour", "src/page.html"), {"hsl(0, 100%, 50%)", "#ff0000", "#00ff00"})
        self.assertEqual(self.values("colour", "src/app.tsx"), {"#ff8800"})
        self.assertEqual(self.values("colour", "android/colors.xml"), {"#FF00FF00"})

    def test_palette_colours_selectors_comments_and_urls_pass(self) -> None:
        everything = {f.value.lower() for f in self.report.findings}
        for value in ("#0f766e", "#fab", "#c0ffee", "url(#grad)", "#ff0f766e", "rgba(105, 229, 189, 0.5)"):
            self.assertNotIn(value, everything)

    def test_colour_findings_name_the_nearest_token(self) -> None:
        finding = next(f for f in self.active if f.value == "#ff0000")
        self.assertIn("nearest palette colour", finding.message)
        self.assertEqual(finding.line, 11)

    def test_disallowed_font_family(self) -> None:
        self.assertEqual(self.values("font"), {"Inter"})

    def test_third_party_font_requests(self) -> None:
        paths = {f.path for f in self.active if f.check == "font-host"}
        self.assertEqual(paths, {"src/styles.css", "src/page.html"})

    def test_logo_like_file_that_is_not_a_kit_file(self) -> None:
        self.assertEqual(self.values("logo"), {"logo.svg"})

    def test_vendored_tokens_a_major_version_behind_is_an_error(self) -> None:
        finding = next(f for f in self.active if f.check == "tokens-pin")
        self.assertEqual(finding.path, "src/brand/tokens.css")
        self.assertEqual(finding.level, "error")

    def test_agents_section_missing(self) -> None:
        self.assertEqual(self.values("agents"), {"Brand and styling"})

    def test_allowlist_entry_applies_only_to_its_value(self) -> None:
        allowed = [f for f in self.report.findings if f.allowed_by]
        self.assertEqual([f.value for f in allowed], ["#123456"])
        self.assertIn("#abcdef", self.values("colour", "src/legacy.css"))

    def test_expired_and_font_host_entries_are_config_problems(self) -> None:
        messages = " | ".join(p.message for p in self.report.config_problems)
        self.assertIn("expired on 2026-01-01", messages)
        self.assertIn("cannot be allowlisted", messages)
        self.assertEqual(len(self.report.config_problems), 2)

    def test_enforce_mode_fails_and_warn_mode_does_not(self) -> None:
        with redirect_stdout(io.StringIO()):
            self.assertEqual(brand_check.main(["--repo", str(self.repo), "--kit", str(ROOT), "--mode", "enforce"]), 1)
            self.assertEqual(brand_check.main(["--repo", str(self.repo), "--kit", str(ROOT), "--mode", "warn"]), 0)

    def test_github_annotations_summary_and_json(self) -> None:
        out = Path(tempfile.mkdtemp())
        buffer = io.StringIO()
        with redirect_stdout(buffer):
            brand_check.main(
                ["--repo", str(self.repo), "--kit", str(ROOT), "--format", "github",
                 "--summary", str(out / "summary.md"), "--json", str(out / "report.json")]
            )
        self.assertIn("::warning file=src/styles.css,line=", buffer.getvalue())
        self.assertIn("| `colour` |", (out / "summary.md").read_text(encoding="utf-8"))
        report = json.loads((out / "report.json").read_text(encoding="utf-8"))
        self.assertEqual(report["mode"], "warn")
        self.assertTrue(any(f["check"] == "logo" for f in report["findings"]))
        shutil.rmtree(out)


class CleanRepositoryTest(unittest.TestCase):
    def setUp(self) -> None:
        self.repo = copy_fixture("repo-clean")
        vendor.Vendor(self.repo, ROOT, dry_run=False).init("src/brand", "public/fonts")

    def tearDown(self) -> None:
        shutil.rmtree(self.repo.parent, ignore_errors=True)

    def test_clean_repository_has_no_findings(self) -> None:
        report = brand_check.run(self.repo, ROOT, "enforce", None, today=TODAY)
        self.assertEqual([(f.check, f.path, f.value) for f in report.findings], [])
        self.assertEqual(report.config_problems, [])

    def test_ignore_next_build_output_without_hiding_source(self) -> None:
        for folder in (".next", "next"):
            (self.repo / folder).mkdir()
            (self.repo / folder / "page.css").write_text("a { color: #123456; }", encoding="utf-8")
        report = brand_check.run(self.repo, ROOT, "enforce", None, today=TODAY)
        self.assertEqual([(f.check, f.path) for f in report.findings], [("colour", "next/page.css")])

    def test_colour_exception_uses_the_file_alpha_position(self) -> None:
        (self.repo / ".brand-check.yml").write_text(
            "allow:\n  - check: colour\n    paths: ['colors.xml', 'colors.css']\n"
            "    values: ['#FF00FF00']\n    reason: Legacy colour\n"
            "    issue: https://example.org/1\n    approved_by: '@x'\n    expires: 2027-03-01\n",
            encoding="utf-8",
        )
        # In Android XML the first byte is alpha. In CSS the last byte is alpha.
        (self.repo / "colors.xml").write_text(
            '<resources><color name="green">#8000FF00</color><color name="cyan">#FF00FFFF</color></resources>',
            encoding="utf-8",
        )
        (self.repo / "colors.css").write_text("a { color: #FF00FFFF; background: #8000FF00; }", encoding="utf-8")
        report = brand_check.run(self.repo, ROOT, "enforce", None, today=TODAY)
        self.assertEqual(report.config_problems, [])
        self.assertEqual(
            [(f.path, f.value) for f in report.findings if not f.allowed_by],
            [("colors.css", "#8000FF00"), ("colors.xml", "#FF00FFFF")],
        )

    def test_xml_comments_are_not_colours(self) -> None:
        # The comment spans two lines, so the colour below it must still be reported on line 4.
        (self.repo / "strings.xml").write_text(
            "<resources>\n<!-- Android #104 (partial):\n     follows #105. -->\n"
            '<color name="green">#FF00FF00</color>\n</resources>\n',
            encoding="utf-8",
        )
        report = brand_check.run(self.repo, ROOT, "enforce", None, today=TODAY)
        self.assertEqual(
            [(f.check, f.path, f.line, f.value) for f in report.findings],
            [("colour", "strings.xml", 4, "#FF00FF00")],
        )

    def test_xml_comment_markers_in_cdata_are_literal(self) -> None:
        (self.repo / "strings.xml").write_text(
            "<resources>\n"
            '<string name="example"><![CDATA[<!-- #FF00FFFF -->]]></string>\n'
            '<string name="opener"><![CDATA[<!--]]></string>\n'
            '<color name="green">#FF00FF00</color><!-- Android #104 -->\n'
            "</resources>\n",
            encoding="utf-8",
        )
        report = brand_check.run(self.repo, ROOT, "enforce", None, today=TODAY)
        self.assertEqual([(f.line, f.value) for f in report.findings], [(2, "#FF00FFFF"), (4, "#FF00FF00")])

    def test_xml_comment_opener_in_processing_instruction_does_not_hide_colour(self) -> None:
        (self.repo / "strings.xml").write_text(
            "<resources>\n"
            "<?note <!-- ?>\n"
            '<color name="green">#FF00FF00</color>\n'
            "<!-- Android #104 -->\n"
            "</resources>\n",
            encoding="utf-8",
        )
        report = brand_check.run(self.repo, ROOT, "enforce", None, today=TODAY)
        self.assertEqual(
            [(f.check, f.path, f.line, f.value) for f in report.findings],
            [("colour", "strings.xml", 3, "#FF00FF00")],
        )

    def test_xml_url_filtering_stays_within_individual_values(self) -> None:
        (self.repo / "strings.xml").write_text(
            "<resources>\n"
            '<string name="prefix">See url(foo</string>\n'
            "<!-- Android #104 (partial) -->\n"
            '<color name="green">#FF00FF00</color>\n'
            '<string name="suffix">bar)</string>\n'
            '<item a="url(open" b="#FF00FFFF" c="close)" />\n'
            '<item style="background: url(#123456); color: #112233" />\n'
            '<string name="ref">url(#456789)</string>\n'
            "</resources>\n",
            encoding="utf-8",
        )
        report = brand_check.run(self.repo, ROOT, "enforce", None, today=TODAY)
        self.assertEqual(
            [(f.check, f.path, f.line, f.value) for f in report.findings],
            [
                ("colour", "strings.xml", 4, "#FF00FF00"),
                ("colour", "strings.xml", 6, "#FF00FFFF"),
                ("colour", "strings.xml", 7, "#112233"),
            ],
        )

    def test_xml_comment_markers_in_attributes_and_doctype_do_not_hide_colours(self) -> None:
        (self.repo / "strings.xml").write_text(
            "<!DOCTYPE resources [\n"
            '  <!ENTITY opener "<!--">\n'
            "  <!-- doctype comment ]> #104 -->\n"
            "]>\n"
            "<resources>\n"
            '  <item title="<!--" label="a > b" color="#FF00FF00" />\n'
            "  <item note='<!--' tint='#FF00FFFF' />\n"
            "  <!-- Android #105 -->\n"
            "</resources>\n",
            encoding="utf-8",
        )
        report = brand_check.run(self.repo, ROOT, "enforce", None, today=TODAY)
        self.assertEqual(
            [(f.check, f.path, f.line, f.value) for f in report.findings],
            [
                ("colour", "strings.xml", 6, "#FF00FF00"),
                ("colour", "strings.xml", 7, "#FF00FFFF"),
            ],
        )

    def test_older_minor_release_is_only_a_warning(self) -> None:
        tokens = self.repo / "src" / "brand" / "tokens.css"
        major = kitlib.kit_version(kitlib.load_tokens()).split(".")[0]
        text = tokens.read_text(encoding="utf-8")
        tokens.write_text(text.replace(f"pick-your-ai-brand-kit v{kitlib.kit_version(kitlib.load_tokens())}", f"pick-your-ai-brand-kit v{major}.0.0", 1), encoding="utf-8")
        kit = brand_check.Kit(ROOT)
        kit.version_tuple = (int(major), 9, 0)
        kit.version = f"{major}.9.0"
        scanner = brand_check.Scanner(kit, brand_check.Config(None, TODAY), self.repo)
        scanner.scan_file("src/brand/tokens.css", tokens)
        scanner.finish()
        pins = [f for f in scanner.findings if f.check == "tokens-pin"]
        self.assertEqual(len(pins), 1)
        self.assertEqual(pins[0].level, "warning")

    def test_vendor_update_refreshes_an_old_copy(self) -> None:
        tokens = self.repo / "src" / "brand" / "tokens.css"
        tokens.write_text("/*! pick-your-ai-brand-kit v0.1.0 | tokens/tokens.css | MIT */\n", encoding="utf-8")
        workflow = self.repo / ".github" / "workflows" / "brand-check.yml"
        workflow.parent.mkdir(parents=True)
        workflow.write_text(
            "jobs:\n  brand-check:\n    uses: Pick-Your-AI/pick-your-ai-brand-kit/.github/workflows/brand-check.yml@v0\n"
            "    with:\n      kit-ref: v0\n",
            encoding="utf-8",
        )
        updater = vendor.Vendor(self.repo, ROOT, dry_run=False)
        updater.update()
        self.assertEqual(tokens.read_bytes(), (ROOT / "tokens" / "tokens.css").read_bytes())
        major = kitlib.kit_version(kitlib.load_tokens()).split(".")[0]
        self.assertIn(f"brand-check.yml@v{major}", workflow.read_text(encoding="utf-8"))
        self.assertIn(f"kit-ref: v{major}", workflow.read_text(encoding="utf-8"))


class ParsingTest(unittest.TestCase):
    def test_parse_colour(self) -> None:
        cases = {
            "#fff": "#ffffff",
            "#69E5BD55": "#69e5bd",
            "rgb(105 229 189 / 50%)": "#69e5bd",
            "rgba(105, 229, 189, 0.5)": "#69e5bd",
            "hsl(0, 100%, 50%)": "#ff0000",
            "hsl(120deg 100% 25%)": "#008000",
        }
        for literal, expected in cases.items():
            self.assertEqual(brand_check.parse_colour(literal), expected, literal)
        self.assertIsNone(brand_check.parse_colour("rgb(var(--x), 1)"))
        self.assertEqual(brand_check.parse_colour("#FF0F766E", argb=True), "#0f766e")
        self.assertEqual(brand_check.parse_colour("#F0F0", argb=True), "#00ff00")
        self.assertEqual(brand_check.parse_colour("#F0F0"), "#ff00ff")

    def test_issue_references_in_test_titles_are_not_colours(self) -> None:
        scanner = brand_check.Scanner(brand_check.Kit(ROOT), brand_check.Config(None, TODAY), ROOT)
        script = """describe('contract generator inventory (#450)', () => {
  test("INDEX.md (vocabulary index, #382)", () => {
    const accent = "#450";
    const gradient = 'linear-gradient(#123, #382)';
    const label = 'Swatch (#123)';
  });
  it('renders #383 (#450)', () => expect(accent).toBe("#383"));
});"""
        scanner.scan_script("inventory.test.ts", script)
        self.assertEqual(
            [(f.line, f.value) for f in scanner.findings],
            [(3, "#450"), (4, "#123"), (4, "#382"), (5, "#123"), (7, "#383"), (7, "#383")],
        )

    def test_similar_text_in_a_regular_script_is_still_checked(self) -> None:
        scanner = brand_check.Scanner(brand_check.Kit(ROOT), brand_check.Config(None, TODAY), ROOT)
        scanner.scan_script("legend.ts", "describe('Swatch (#450)', render);")
        self.assertEqual([f.value for f in scanner.findings], ["#450"])

    def test_xml_colour_spans_preserve_exact_line_and_column_offsets(self) -> None:
        xml = (
            '<?xml version="1.0" encoding="utf-8"?>\n'
            "<?note <!-- ?>\n"
            "<!-- multiline #104\n"
            "     and #105 -->\n"
            "<resources>\n"
            '  <string name="prefix">url(foo</string><!-- ) -->\n'
            '  <color name="green">#FF00FF00</color>\n'
            '  <string name="suffix">bar)</string>\n'
            '  <item title="<!--" color="#112233"\n'
            '        accent="#445566" />\n'
            '  <string name="raw"><![CDATA[<!-- #FF00FFFF -->]]></string>\n'
            "</resources>\n"
        )
        found = []
        for base, span in brand_check.xml_colour_spans(xml):
            self.assertEqual(xml[base : base + len(span)], span)
            for pos, literal, _ in brand_check.colours_in_value(span, None, argb=True):
                offset = base + pos
                self.assertEqual(xml[offset : offset + len(literal)], literal)
                line = xml.count("\n", 0, offset) + 1
                col = offset - xml.rfind("\n", 0, offset)
                found.append((line, col, literal))
        self.assertEqual(
            found,
            [
                (7, 23, "#FF00FF00"),
                (9, 29, "#112233"),
                (10, 17, "#445566"),
                (11, 36, "#FF00FFFF"),
            ],
        )

    def test_xml_unclosed_and_malformed_constructs_preserve_visible_colours(self) -> None:
        cases = [
            ("<resources><color>#FF00FF00</color><!-- unclosed #104", [(1, "#FF00FF00")]),
            ("<resources><string><![CDATA[#FF00FF00", [(1, "#FF00FF00")]),
            ('<resources><item color="#FF00FF00', [(1, "#FF00FF00")]),
            ("<resources><broken\n<color>#FF00FF00</color></resources>", [(2, "#FF00FF00")]),
            ("<resources><string>a < b #FF00FF00</string></resources>", [(1, "#FF00FF00")]),
            ("<resources><?unclosed <!-- #104", []),
        ]
        kit = brand_check.Kit(ROOT)
        for xml, expected in cases:
            scanner = brand_check.Scanner(kit, brand_check.Config(None, TODAY), ROOT)
            scanner.scan_xml("sample.xml", xml)
            self.assertEqual([(f.line, f.value) for f in scanner.findings], expected, xml)

    def test_globs(self) -> None:
        rx = brand_check.glob_to_regex
        self.assertTrue(rx("**/fixtures/**").match("tests/fixtures/a.css"))
        self.assertTrue(rx("**/fixtures/**").match("fixtures/a.css"))
        self.assertFalse(rx("dist/**").match("src/dist.css"))
        self.assertTrue(rx("src/*.css").match("src/a.css"))
        self.assertFalse(rx("src/*.css").match("src/deep/a.css"))
        for pattern in (".github/**", "./.github/**", "/.github/**"):
            self.assertTrue(rx(pattern).match(".github/banner.svg"), pattern)
            self.assertFalse(rx(pattern).match("github/banner.svg"), pattern)

    def test_allow_entry_more_than_180_days_away_is_rejected(self) -> None:
        folder = Path(tempfile.mkdtemp())
        config = folder / ".brand-check.yml"
        config.write_text(
            "allow:\n  - check: colour\n    paths: ['a.css']\n    values: ['#123456']\n    reason: r\n"
            "    issue: https://example.org/1\n    approved_by: '@x'\n    expires: 2027-12-31\n",
            encoding="utf-8",
        )
        parsed = brand_check.Config(config, TODAY)
        self.assertEqual(parsed.allow, [])
        self.assertIn("more than 180 days", parsed.problems[0].message)
        shutil.rmtree(folder)

    def test_font_shorthand(self) -> None:
        kit = brand_check.Kit(ROOT)
        scanner = brand_check.Scanner(kit, brand_check.Config(None, TODAY), ROOT)
        css = ".a { font: italic 600 12px/1.5 'Comic Sans MS', sans-serif; } .b { font: 600 10px var(--font-mono); }"
        scanner.scan_css("x.css", css, 0, css)
        self.assertEqual([f.value for f in scanner.findings if f.check == "font"], ["Comic Sans MS"])

    def test_apple_colorset_parsing_and_filtering(self) -> None:
        repo = Path(tempfile.mkdtemp(prefix="brand-check-colorset-"))
        try:
            (repo / "AGENTS.md").write_text(
                "## Brand and styling\n\nhttps://github.com/Pick-Your-AI/pick-your-ai-brand-kit\n",
                encoding="utf-8",
            )
            accent = repo / "App" / "Assets.xcassets" / "AccentColor.colorset"
            accent.mkdir(parents=True)
            (accent / "Contents.json").write_text(
                json.dumps(
                    {
                        "colors": [
                            {
                                "idiom": "universal",
                                "color": {
                                    "color-space": "srgb",
                                    "components": {"red": "0.075", "green": "0.467", "blue": "0.369", "alpha": "1.000"},
                                },
                            },
                            {
                                "idiom": "universal",
                                "color": {
                                    "color-space": "srgb",
                                    "components": {"red": "0x0F", "green": "0x76", "blue": "0x6E", "alpha": "1.000"},
                                },
                            },
                            {
                                "idiom": "universal",
                                "color": {
                                    "color-space": "srgb",
                                    "components": {"red": "0.176", "green": "0.831", "blue": "0.749", "alpha": "1.000"},
                                },
                            },
                        ]
                    },
                    indent=2,
                ),
                encoding="utf-8",
            )
            (repo / "App" / "other.json").write_text(
                json.dumps({"colors": [{"color": {"color-space": "srgb", "components": {"red": "1", "green": "0", "blue": "0"}}}]}),
                encoding="utf-8",
            )
            report = brand_check.run(repo, ROOT, "enforce", None, today=TODAY)
            self.assertEqual(len(report.findings), 1)
            self.assertEqual(report.findings[0].check, "colour")
            self.assertEqual(report.findings[0].value, "#2dd4bf")
            self.assertIn("AccentColor.colorset/Contents.json", report.findings[0].path)
            self.assertIn("nearest palette colour", report.findings[0].message)
        finally:
            shutil.rmtree(repo, ignore_errors=True)


    def test_colorset_display_p3_is_converted_to_srgb(self) -> None:
        parse = brand_check.parse_colorset_components
        # Display P3 equivalents of brand teal and the dark accent mint.
        teal = {"red": "0.2093", "green": "0.4557", "blue": "0.4304"}
        mint = {"red": "0.5423", "green": "0.8871", "blue": "0.7500"}
        self.assertEqual(parse(teal, "display-p3"), "#0f766e")
        self.assertEqual(parse(mint, "display-p3"), "#69e5bd")
        # Read as sRGB, the same numbers are a different colour.
        self.assertNotEqual(parse(teal, "srgb"), "#0f766e")

    def test_colorset_plain_integers_are_8_bit(self) -> None:
        parse = brand_check.parse_colorset_components
        self.assertEqual(parse({"red": "1", "green": "0", "blue": "0"}), "#010000")
        self.assertEqual(parse({"red": "15", "green": "118", "blue": "110"}), "#0f766e")
        self.assertEqual(parse({"red": 15, "green": 118, "blue": 110}), "#0f766e")
        self.assertEqual(parse({"red": "1.000", "green": "0.000", "blue": "0.000"}), "#ff0000")
        self.assertIsNone(parse({"red": "256", "green": "0", "blue": "0"}))

    def test_colorset_extended_srgb_is_clamped_not_skipped(self) -> None:
        parse = brand_check.parse_colorset_components
        self.assertEqual(parse({"red": "1.200", "green": "-0.100", "blue": "0.000"}, "extended-srgb"), "#ff0000")
        self.assertIsNone(parse({"red": "1.200", "green": "0.000", "blue": "0.000"}, "srgb"))

    def test_colorset_scan_converts_p3_and_skips_generic_rgb(self) -> None:
        repo = Path(tempfile.mkdtemp(prefix="brand-check-colorset-p3-"))
        try:
            (repo / "AGENTS.md").write_text(
                "## Brand and styling\n\nhttps://github.com/Pick-Your-AI/pick-your-ai-brand-kit\n",
                encoding="utf-8",
            )
            def colorset(name: str, space: str, comps: dict) -> None:
                folder = repo / "App" / "Assets.xcassets" / f"{name}.colorset"
                folder.mkdir(parents=True)
                body = {"colors": [{"idiom": "universal", "color": {"color-space": space, "components": comps}}]}
                (folder / "Contents.json").write_text(json.dumps(body), encoding="utf-8")
            colorset("Teal", "display-p3", {"red": "0.2093", "green": "0.4557", "blue": "0.4304", "alpha": "1.000"})
            colorset("Legacy", "generic-rgb", {"red": "1.000", "green": "0.000", "blue": "0.000", "alpha": "1.000"})
            report = brand_check.run(repo, ROOT, "enforce", None, today=TODAY)
            self.assertEqual(report.findings, [])
        finally:
            shutil.rmtree(repo, ignore_errors=True)


if __name__ == "__main__":
    unittest.main()
