"""Validate tokens/tokens.json and generate everything derived from it.

Generated outputs:
  tokens/tokens.css        CSS custom properties, light and dark themes
  tokens/tokens.flat.json  Resolved values for non-CSS consumers (apps, scripts, canvas)
  colours.md               The palette, semantic token and contrast tables between
                           "BEGIN GENERATED" / "END GENERATED" markers
  fonts/fonts.css          Only its first-line version header is kept in step

Usage:
  python scripts/build_tokens.py          write the outputs
  python scripts/build_tokens.py --check  exit 1 if any output is out of date, a token is
                                          invalid or a contrast pair is below its floor
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import kitlib  # noqa: E402

ROOT = kitlib.KIT_ROOT
CSS_PATH = ROOT / "tokens" / "tokens.css"
FLAT_PATH = ROOT / "tokens" / "tokens.flat.json"
COLOURS_MD = ROOT / "colours.md"
REPO_URL = "https://github.com/Pick-Your-AI/pick-your-ai-brand-kit"

SHORT_NAMES = {
    ("font", "family", "display"): "--font-display",
    ("font", "family", "body"): "--font-body",
    ("font", "family", "mono"): "--font-mono",
}
UNTHEMED_GROUPS = ("font", "space", "radius", "shadow", "focus", "target", "motion")


def css_value(token_type: str, value) -> str:
    if token_type == "fontFamily":
        families = value if isinstance(value, list) else [value]
        generic = {"serif", "sans-serif", "monospace", "system-ui", "ui-monospace", "ui-sans-serif", "ui-serif", "cursive", "fantasy"}
        return ", ".join(f if f in generic else f'"{f}"' for f in families)
    if token_type == "cubicBezier":
        return "cubic-bezier(" + ", ".join(f"{v:g}" for v in value) + ")"
    if token_type == "shadow":
        return f"{value['offsetX']} {value['offsetY']} {value['blur']} {value['spread']} {value['color']}"
    if token_type == "number":
        return f"{value:g}"
    return str(value)


def token_css_name(path: tuple) -> str:
    if path in SHORT_NAMES:
        return SHORT_NAMES[path]
    if path[:2] in (("font", "line-height"), ("font", "letter-spacing")):
        path = path[1:]
    return "--" + "-".join(path)


def theme_lines(tokens: dict, theme: str, indent: str) -> list[str]:
    lines = [f"{indent}color-scheme: {theme};"]
    for path, token, _ in kitlib.iter_tokens(tokens["theme"][theme]):
        alias = token["$value"][1:-1].removeprefix("palette.")
        value = kitlib.resolve(tokens, token["$value"])
        lines.append(f"{indent}{kitlib.css_name('.'.join(path))}: {value}; /* {alias} */")
    lines.append(f"{indent}--focus-ring: var(--focus-width) solid var(--color-focus);")
    return lines


def build_css(tokens: dict) -> str:
    version = kitlib.kit_version(tokens)
    out = [
        f"/*! pick-your-ai-brand-kit v{version} | tokens/tokens.css | MIT | {REPO_URL}",
        " * Generated from tokens/tokens.json by scripts/build_tokens.py. Do not edit by hand:",
        " * change tokens.json and rebuild, or copy a released file and keep this header.",
        " *",
        " * Themes: follows the system preference. An explicit choice wins: class=\"light\" or",
        " * class=\"dark\" on <html>, or data-theme=\"light|dark\" on <html> or any element.",
        " */",
        ":root {",
        "  /* Palette: every colour the brand uses. Prefer the semantic --color-* tokens below. */",
    ]
    for path, token, _ in kitlib.iter_tokens(tokens["palette"]):
        out.append(f"  --palette-{'-'.join(path)}: {token['$value']};")
    for group in UNTHEMED_GROUPS:
        out.append(f"  /* {group} */")
        for path, token, token_type in kitlib.iter_tokens(tokens[group], (group,)):
            value = kitlib.resolve(tokens, token["$value"])
            out.append(f"  {token_css_name(path)}: {css_value(token_type, value)};")
    out.append("}")
    out.append("")
    out.append("/* Dark theme: the default, and any element marked data-theme=\"dark\". */")
    out.append(":root,\n:root.dark,\n:root[data-theme=\"dark\"],\n[data-theme=\"dark\"] {")
    out.extend(theme_lines(tokens, "dark", "  "))
    out.append("}")
    out.append("")
    out.append("/* Light theme from the system preference, unless dark was chosen explicitly. */")
    out.append("@media (prefers-color-scheme: light) {")
    out.append("  :root:not(.dark):not([data-theme=\"dark\"]) {")
    out.extend(theme_lines(tokens, "light", "    "))
    out.append("  }")
    out.append("}")
    out.append("")
    out.append("/* Light theme chosen explicitly, and any element marked data-theme=\"light\". */")
    out.append(":root.light,\n:root[data-theme=\"light\"],\n[data-theme=\"light\"] {")
    out.extend(theme_lines(tokens, "light", "  "))
    out.append("}")
    out.append("")
    durations = [path for path, _, _ in kitlib.iter_tokens(tokens["motion"]["duration"], ("motion", "duration"))]
    out.append("/* Reduced motion: transitions and animations driven by these tokens stop. */")
    out.append("@media (prefers-reduced-motion: reduce) {")
    out.append("  :root {")
    for path in durations:
        out.append(f"    {token_css_name(path)}: 0ms;")
    out.append("  }")
    out.append("}")
    out.append("")
    out.append("/* Forced colours (Windows high contrast): use the system's own colours. The repeated")
    out.append("   selectors outrank every theme selector above, whichever way the theme was chosen. */")
    out.append("@media (forced-colors: active) {")
    out.append("  :root:root:root:root,\n  [data-theme][data-theme] {")
    out.append("    --color-focus: Highlight;")
    out.append("    --color-border-strong: CanvasText;")
    out.append("  }")
    out.append("}")
    return "\n".join(out) + "\n"


def build_flat(tokens: dict) -> str:
    flat = {
        "kit": "pick-your-ai-brand-kit",
        "version": kitlib.kit_version(tokens),
        "generated_from": "tokens/tokens.json",
        "palette": {name: value for name, value in kitlib.palette(tokens).items()},
        "themes": {},
        "tokens": {},
    }
    for theme in kitlib.THEMES:
        flat["themes"][theme] = {kitlib.css_name(name): value for name, value in kitlib.theme_colours(tokens, theme).items()}
    for group in UNTHEMED_GROUPS:
        for path, token, token_type in kitlib.iter_tokens(tokens[group], (group,)):
            flat["tokens"][token_css_name(path)] = css_value(token_type, kitlib.resolve(tokens, token["$value"]))
    return json.dumps(flat, indent=2) + "\n"


def palette_table(tokens: dict) -> str:
    rows = ["| Name | Hex | Notes |", "| --- | --- | --- |"]
    for path, token, _ in kitlib.iter_tokens(tokens["palette"]):
        name = ".".join(path)
        rows.append(f"| `{name}` | `{token['$value']}` | {token.get('$description', '')} |".replace(" |  |", " | |"))
    return "\n".join(rows)


def semantic_table(tokens: dict) -> str:
    dark = kitlib.theme_colours(tokens, "dark")
    light = kitlib.theme_colours(tokens, "light")
    descriptions = {".".join(path): token.get("$description", "") for path, token, _ in kitlib.iter_tokens(tokens["theme"]["dark"])}
    for path, token, _ in kitlib.iter_tokens(tokens["theme"]["light"]):
        descriptions[".".join(path)] = descriptions.get(".".join(path)) or token.get("$description", "")
    rows = ["| Token | Dark | Light | Use |", "| --- | --- | --- | --- |"]
    for name in dark:
        rows.append(f"| `{kitlib.css_name(name)}` | `{dark[name]}` | `{light[name]}` | {descriptions.get(name, '')} |")
    return "\n".join(rows)


def contrast_table(tokens: dict) -> str:
    rows = [
        "| Theme | Text or mark | On | Ratio | Needs | Result | Use |",
        "| --- | --- | --- | --- | --- | --- | --- |",
    ]
    for row in kitlib.contrast_rows(tokens):
        result = "Pass" if row["pass"] else "**Fail**"
        rows.append(
            f"| {row['theme']} | `{kitlib.css_name(row['fg'])}` `{row['fg_hex']}` | `{kitlib.css_name(row['bg'])}` `{row['bg_hex']}` "
            f"| {row['ratio']:.2f}:1 | {row['min']:g}:1 | {result} | {row['use']} |"
        )
    return "\n".join(rows)


def replace_block(text: str, name: str, body: str) -> str:
    pattern = re.compile(
        rf"(<!-- BEGIN GENERATED: {name}[^\n]*-->\n)(.*?)(<!-- END GENERATED: {name} -->)",
        re.DOTALL,
    )
    if not pattern.search(text):
        raise SystemExit(f"colours.md has no generated block named '{name}'")
    return pattern.sub(lambda m: m.group(1) + body + "\n" + m.group(3), text)


def build_colours_md(tokens: dict, current: str) -> str:
    text = replace_block(current, "palette", palette_table(tokens))
    text = replace_block(text, "semantic", semantic_table(tokens))
    return replace_block(text, "contrast", contrast_table(tokens))


FONTS_CSS = ROOT / "fonts" / "fonts.css"
HEADER_VERSION_RE = re.compile(r"^(/\*! pick-your-ai-brand-kit v)\d+\.\d+\.\d+")


def stamp_version(text: str, version: str) -> str:
    """Keep the version in a hand-written file's first-line header in step with tokens.json."""
    first, _, rest = text.partition("\n")
    if not HEADER_VERSION_RE.match(first):
        raise SystemExit("fonts/fonts.css must start with '/*! pick-your-ai-brand-kit vX.Y.Z'")
    return HEADER_VERSION_RE.sub(lambda m: m.group(1) + version, first) + "\n" + rest


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--check", action="store_true", help="verify instead of writing")
    args = parser.parse_args()

    tokens = kitlib.load_tokens()
    problems = kitlib.validate(tokens)
    if problems:
        for problem in problems:
            print(f"tokens.json: {problem}", file=sys.stderr)
        return 1

    failures = [row for row in kitlib.contrast_rows(tokens) if not row["pass"]]
    for row in failures:
        print(
            f"contrast: {row['theme']} {row['fg']} {row['fg_hex']} on {row['bg']} {row['bg_hex']} "
            f"is {row['ratio']:.2f}:1, needs {row['min']:g}:1 ({row['use']})",
            file=sys.stderr,
        )

    outputs = {
        CSS_PATH: build_css(tokens),
        FLAT_PATH: build_flat(tokens),
        COLOURS_MD: build_colours_md(tokens, COLOURS_MD.read_text(encoding="utf-8")),
        FONTS_CSS: stamp_version(FONTS_CSS.read_text(encoding="utf-8"), kitlib.kit_version(tokens)),
    }
    stale = []
    for path, content in outputs.items():
        current = path.read_text(encoding="utf-8") if path.exists() else None
        if current != content:
            stale.append(path)
            if not args.check:
                path.write_text(content, encoding="utf-8")
    if args.check:
        for path in stale:
            print(f"out of date: {path.relative_to(ROOT)} (run python scripts/build_tokens.py)", file=sys.stderr)
        return 1 if stale or failures else 0
    for path in stale:
        print(f"wrote {path.relative_to(ROOT)}")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
