"""brand-check: check a repository against the Pick Your AI brand kit.

Checks (decision 0005):
  colour      colour literals outside the kit palette (alpha ignored), including CSS/HTML/SVG/JS/TS, Android XML, and Apple .colorset/Contents.json
  font        font families outside the brand families, their fallbacks and system fonts
  font-host   requests to third-party font services
  logo        logo-like files that are not current kit files (by SHA-256)
  tokens-pin  vendored kit files older than this kit release, or no vendored tokens.css
  agents      AGENTS.md missing the "Brand and styling" section that links to the kit

Usage:
  python brand_check.py --repo PATH [--kit PATH] [--mode warn|enforce]
                        [--config FILE] [--format text|github] [--summary FILE] [--json FILE]

In warn mode the exit status is always 0. In enforce mode it is 1 when any error-level
finding remains after the repository's allowlist. Configuration lives in .brand-check.yml at
the repository root (see templates/brand-check.yml in the kit).
"""

from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import os
import re
import subprocess
import sys
from collections.abc import Iterator
from dataclasses import asdict, dataclass, field
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import kitlib  # noqa: E402

CHECKS = ("colour", "font", "font-host", "logo", "tokens-pin", "agents")
KIT_REPO = "github.com/Pick-Your-AI/pick-your-ai-brand-kit"
MAX_ALLOW_DAYS = 180
MAX_FILE_BYTES = 2_000_000
MAX_ANNOTATIONS = 50

DEFAULT_IGNORES = (
    ".git/**",
    "**/node_modules/**",
    "**/vendor/**",
    "**/third_party/**",
    "dist/**",
    "build/**",
    "out/**",
    "coverage/**",
    ".next/**",
    "**/*.min.css",
    "**/*.min.js",
    "**/*.map",
    "**/fixtures/**",
    "**/__snapshots__/**",
    "**/snapshots/**",
    "**/baselines/**",
    "contracts/**",
    ".brand-kit/**",
    "**/.brand-kit/**",
    "package-lock.json",
)

CSS_EXT = {".css", ".scss", ".sass", ".less", ".pcss"}
MARKUP_EXT = {".html", ".htm", ".xhtml", ".vue", ".svelte", ".astro"}
SVG_EXT = {".svg"}
SCRIPT_EXT = {".js", ".jsx", ".ts", ".tsx", ".mjs", ".cjs"}
XML_EXT = {".xml"}
LOGO_EXT = {".svg", ".png", ".ico", ".webp", ".jpg", ".jpeg", ".gif"}
COLORSET_SUFFIX = ".colorset/contents.json"
# generic-rgb (Apple's legacy gamma 1.8 space) is not scanned: converting it needs that profile.
COLORSET_SPACES = frozenset({"srgb", "extended-srgb", "display-p3"})

BRAND_FAMILIES = {"space grotesk", "dm sans", "ibm plex mono"}
ALLOWED_FAMILIES = BRAND_FAMILIES | {f + " fallback" for f in BRAND_FAMILIES} | {
    # generic families
    "serif", "sans-serif", "monospace", "cursive", "fantasy", "system-ui", "ui-sans-serif",
    "ui-serif", "ui-monospace", "ui-rounded", "emoji", "math", "fangsong",
    # system and metric-compatible fallbacks
    "-apple-system", "blinkmacsystemfont", "segoe ui", "roboto", "helvetica", "helvetica neue",
    "arial", "liberation sans", "noto sans", "ubuntu", "cantarell", "oxygen", "fira sans",
    "droid sans", "sf pro text", "sf pro display", "courier new", "liberation mono",
    "dejavu sans mono", "menlo", "monaco", "consolas", "sfmono-regular", "sf mono", "cascadia code",
    "apple color emoji", "segoe ui emoji", "segoe ui symbol", "noto color emoji",
    # css-wide keywords
    "inherit", "initial", "unset", "revert", "revert-layer",
}
COLOUR_KEYWORDS = {"transparent", "currentcolor", "inherit", "initial", "unset", "revert", "revert-layer", "none"}
SYSTEM_COLOURS = {
    "canvas", "canvastext", "linktext", "visitedtext", "activetext", "buttonface", "buttontext",
    "buttonborder", "field", "fieldtext", "highlight", "highlighttext", "selecteditem",
    "selecteditemtext", "mark", "marktext", "graytext", "accentcolor", "accentcolortext",
}
NAMED_COLOURS = {
    "aliceblue": "#f0f8ff", "antiquewhite": "#faebd7", "aqua": "#00ffff", "aquamarine": "#7fffd4",
    "azure": "#f0ffff", "beige": "#f5f5dc", "bisque": "#ffe4c4", "black": "#000000",
    "blanchedalmond": "#ffebcd", "blue": "#0000ff", "blueviolet": "#8a2be2", "brown": "#a52a2a",
    "burlywood": "#deb887", "cadetblue": "#5f9ea0", "chartreuse": "#7fff00", "chocolate": "#d2691e",
    "coral": "#ff7f50", "cornflowerblue": "#6495ed", "cornsilk": "#fff8dc", "crimson": "#dc143c",
    "cyan": "#00ffff", "darkblue": "#00008b", "darkcyan": "#008b8b", "darkgoldenrod": "#b8860b",
    "darkgray": "#a9a9a9", "darkgreen": "#006400", "darkgrey": "#a9a9a9", "darkkhaki": "#bdb76b",
    "darkmagenta": "#8b008b", "darkolivegreen": "#556b2f", "darkorange": "#ff8c00",
    "darkorchid": "#9932cc", "darkred": "#8b0000", "darksalmon": "#e9967a", "darkseagreen": "#8fbc8f",
    "darkslateblue": "#483d8b", "darkslategray": "#2f4f4f", "darkslategrey": "#2f4f4f",
    "darkturquoise": "#00ced1", "darkviolet": "#9400d3", "deeppink": "#ff1493",
    "deepskyblue": "#00bfff", "dimgray": "#696969", "dimgrey": "#696969", "dodgerblue": "#1e90ff",
    "firebrick": "#b22222", "floralwhite": "#fffaf0", "forestgreen": "#228b22", "fuchsia": "#ff00ff",
    "gainsboro": "#dcdcdc", "ghostwhite": "#f8f8ff", "gold": "#ffd700", "goldenrod": "#daa520",
    "gray": "#808080", "green": "#008000", "greenyellow": "#adff2f", "grey": "#808080",
    "honeydew": "#f0fff0", "hotpink": "#ff69b4", "indianred": "#cd5c5c", "indigo": "#4b0082",
    "ivory": "#fffff0", "khaki": "#f0e68c", "lavender": "#e6e6fa", "lavenderblush": "#fff0f5",
    "lawngreen": "#7cfc00", "lemonchiffon": "#fffacd", "lightblue": "#add8e6", "lightcoral": "#f08080",
    "lightcyan": "#e0ffff", "lightgoldenrodyellow": "#fafad2", "lightgray": "#d3d3d3",
    "lightgreen": "#90ee90", "lightgrey": "#d3d3d3", "lightpink": "#ffb6c1", "lightsalmon": "#ffa07a",
    "lightseagreen": "#20b2aa", "lightskyblue": "#87cefa", "lightslategray": "#778899",
    "lightslategrey": "#778899", "lightsteelblue": "#b0c4de", "lightyellow": "#ffffe0",
    "lime": "#00ff00", "limegreen": "#32cd32", "linen": "#faf0e6", "magenta": "#ff00ff",
    "maroon": "#800000", "mediumaquamarine": "#66cdaa", "mediumblue": "#0000cd",
    "mediumorchid": "#ba55d3", "mediumpurple": "#9370db", "mediumseagreen": "#3cb371",
    "mediumslateblue": "#7b68ee", "mediumspringgreen": "#00fa9a", "mediumturquoise": "#48d1cc",
    "mediumvioletred": "#c71585", "midnightblue": "#191970", "mintcream": "#f5fffa",
    "mistyrose": "#ffe4e1", "moccasin": "#ffe4b5", "navajowhite": "#ffdead", "navy": "#000080",
    "oldlace": "#fdf5e6", "olive": "#808000", "olivedrab": "#6b8e23", "orange": "#ffa500",
    "orangered": "#ff4500", "orchid": "#da70d6", "palegoldenrod": "#eee8aa", "palegreen": "#98fb98",
    "paleturquoise": "#afeeee", "palevioletred": "#db7093", "papayawhip": "#ffefd5",
    "peachpuff": "#ffdab9", "peru": "#cd853f", "pink": "#ffc0cb", "plum": "#dda0dd",
    "powderblue": "#b0e0e6", "purple": "#800080", "rebeccapurple": "#663399", "red": "#ff0000",
    "rosybrown": "#bc8f8f", "royalblue": "#4169e1", "saddlebrown": "#8b4513", "salmon": "#fa8072",
    "sandybrown": "#f4a460", "seagreen": "#2e8b57", "seashell": "#fff5ee", "sienna": "#a0522d",
    "silver": "#c0c0c0", "skyblue": "#87ceeb", "slateblue": "#6a5acd", "slategray": "#708090",
    "slategrey": "#708090", "snow": "#fffafa", "springgreen": "#00ff7f", "steelblue": "#4682b4",
    "tan": "#d2b48c", "teal": "#008080", "thistle": "#d8bfd8", "tomato": "#ff6347",
    "turquoise": "#40e0d0", "violet": "#ee82ee", "wheat": "#f5deb3", "white": "#ffffff",
    "whitesmoke": "#f5f5f5", "yellow": "#ffff00", "yellowgreen": "#9acd32",
}
COLOUR_PROPS = {
    "color", "background", "background-color", "border", "border-color", "border-top",
    "border-right", "border-bottom", "border-left", "border-top-color", "border-right-color",
    "border-bottom-color", "border-left-color", "border-block", "border-inline", "border-block-color",
    "border-inline-color", "outline", "outline-color", "fill", "stroke", "stop-color", "flood-color",
    "lighting-color", "box-shadow", "text-shadow", "text-decoration", "text-decoration-color",
    "caret-color", "accent-color", "column-rule", "column-rule-color", "scrollbar-color",
    "text-emphasis-color", "-webkit-text-fill-color", "-webkit-text-stroke-color",
}
SVG_COLOUR_ATTRS = ("fill", "stroke", "stop-color", "flood-color", "lighting-color", "color", "bgcolor")

HEX_RE = re.compile(r"(?<![\w&#-])#([0-9a-fA-F]{8}|[0-9a-fA-F]{6}|[0-9a-fA-F]{4}|[0-9a-fA-F]{3})(?![\w-])")
FUNC_RE = re.compile(r"\b(rgba?|hsla?)\(\s*([^()]*)\)", re.IGNORECASE)
URL_RE = re.compile(r"url\([^)]*\)", re.IGNORECASE)
WORD_RE = re.compile(r"(?<![\w-])([a-zA-Z]+)(?![\w-])")
FONT_HOST_RE = re.compile(
    r"(?:https?:)?//(?:fonts\.googleapis\.com|fonts\.gstatic\.com|use\.typekit\.net|p\.typekit\.net|"
    r"fonts\.bunny\.net|api\.fontshare\.com|cdn\.fontshare\.com|kit\.fontawesome\.com|"
    r"use\.fontawesome\.com|fast\.fonts\.net|fonts\.adobe\.com)[^\s\"'<>)]*"
    r"|https?://(?:cdn\.jsdelivr\.net|unpkg\.com|cdnjs\.cloudflare\.com)/[^\s\"'<>)]*"
    r"(?:fontsource|font-awesome|fontawesome|\.woff2?|\.ttf|\.otf|\.eot)[^\s\"'<>)]*",
    re.IGNORECASE,
)
FONT_FACE_RE = re.compile(r"@font-face\s*{[^}]*}", re.IGNORECASE | re.DOTALL)
REMOTE_URL_RE = re.compile(r"url\(\s*['\"]?(https?:)?//", re.IGNORECASE)
HEADER_RE = re.compile(r"pick-your-ai-brand-kit v(\d+)\.(\d+)\.(\d+)\s*\|\s*([\w./-]+)")
LOGO_NAME_RE = re.compile(
    r"^(favicon(-\d+(x\d+)?)?|apple-touch-icon(-\d+x\d+)?(-precomposed)?|mark([-_.].*)?)$"
    r"|(^|[-_.])(logo|logomark|logotype|wordmark|lockup|brand-mark|brandmark)([-_.]|$)",
    re.IGNORECASE,
)
STRING_RE = re.compile(r"'(?:[^'\\\n]|\\.)*'|\"(?:[^\"\\\n]|\\.)*\"|`(?:[^`\\]|\\.)*`", re.DOTALL)
# A trailing issue number in a test title, such as describe('Inventory (#450)', ...).
TEST_TITLE_ISSUE_RE = re.compile(
    r'''^([ \t]*(?:describe|it|test)\(\s*(['"`])[^'"`\n]+ \((?:[\w -]+, )?)#(?=[0-9]+\)\2\s*,)''',
    re.MULTILINE,
)
STYLE_BLOCK_RE = re.compile(r"(<style\b[^>]*>)(.*?)</style>", re.IGNORECASE | re.DOTALL)
STYLE_ATTR_RE = re.compile(r"\bstyle\s*=\s*(\"[^\"]*\"|'[^']*')", re.IGNORECASE)
SVG_ATTR_RE = re.compile(r"\b(" + "|".join(SVG_COLOUR_ATTRS) + r")\s*=\s*(\"[^\"]*\"|'[^']*')", re.IGNORECASE)
FONT_ATTR_RE = re.compile(r"\bfont-family\s*=\s*(\"[^\"]*\"|'[^']*')", re.IGNORECASE)
SCRIPT_BLOCK_RE = re.compile(r"<script\b[^>]*>(.*?)</script>", re.IGNORECASE | re.DOTALL)
GENERIC_RE = re.compile(r"(?<![\w-])(sans-serif|serif|monospace|system-ui|ui-monospace|ui-sans-serif|ui-serif|cursive|fantasy)(?![\w-])", re.IGNORECASE)
FONT_SIZE_RE = re.compile(
    r"(?:^|\s)(?:[\d.]+(?:px|rem|em|%|pt|vw|vh|ex|ch|q|cm|mm|in)|xx-small|x-small|small|medium|large|x-large|xx-large|smaller|larger)"
    r"(?:\s*/\s*[\w.%-]+)?\s+(.+)$",
    re.IGNORECASE,
)
AGENTS_HEADING_RE = re.compile(r"^#{2,6}\s+Brand and styling\b", re.IGNORECASE | re.MULTILINE)


@dataclass
class Finding:
    check: str
    path: str
    line: int
    value: str
    message: str
    level: str = "error"
    allowed_by: str | None = None


@dataclass
class Report:
    mode: str
    kit_version: str
    findings: list[Finding] = field(default_factory=list)
    files_scanned: int = 0
    config_problems: list[Finding] = field(default_factory=list)


# ------------------------------------------------------------------ kit data


class Kit:
    def __init__(self, root: Path) -> None:
        self.root = root
        self.tokens = kitlib.load_tokens(root / "tokens" / "tokens.json")
        self.version = kitlib.kit_version(self.tokens)
        self.version_tuple = tuple(int(p) for p in self.version.split("."))
        self.palette = kitlib.palette_rgb_set(self.tokens)
        self.names = kitlib.palette_names_by_hex(self.tokens)
        self.logo_current = self._checksums(root / "logo" / "checksums.txt")
        self.logo_retired = self._checksums(root / "logo" / "retired-checksums.txt")

    @staticmethod
    def _checksums(path: Path) -> dict[str, str]:
        result = {}
        if path.exists():
            for line in path.read_text(encoding="utf-8").splitlines():
                line = line.strip()
                if line and not line.startswith("#"):
                    digest, _, name = line.partition("  ")
                    result[digest.lower()] = name
        return result

    def nearest(self, hex_value: str) -> str:
        best = min(self.palette, key=lambda p: kitlib.delta_e(hex_value, p))
        names = [n for n in self.names.get(best, []) if n.startswith("--")] or self.names.get(best, [])
        label = names[0] if names else best
        return f"nearest palette colour {best} ({label}), ΔE {kitlib.delta_e(hex_value, best):.1f}"


# ------------------------------------------------------------------ config


def glob_to_regex(pattern: str) -> re.Pattern:
    # Strip path prefixes, keeping the leading dot in names like .next.
    pattern = re.sub(r"^(?:\./|/)+", "", pattern.strip())
    out, i = "", 0
    while i < len(pattern):
        if pattern.startswith("**/", i):
            out += "(?:.*/)?"
            i += 3
        elif pattern.startswith("**", i):
            out += ".*"
            i += 2
        elif pattern[i] == "*":
            out += "[^/]*"
            i += 1
        elif pattern[i] == "?":
            out += "[^/]"
            i += 1
        else:
            out += re.escape(pattern[i])
            i += 1
    if pattern.endswith("/"):
        out += ".*"
    return re.compile("^" + out + "$")


class Config:
    def __init__(self, path: Path | None, today: dt.date) -> None:
        self.checks = set(CHECKS)
        self.ignores = [glob_to_regex(p) for p in DEFAULT_IGNORES]
        self.allow: list[dict] = []
        self.problems: list[Finding] = []
        self.source = path.name if path else ".brand-check.yml"
        if path and path.exists():
            self._load(path, today)

    def _problem(self, message: str) -> None:
        self.problems.append(Finding("config", self.source, 1, "", message))

    def _load(self, path: Path, today: dt.date) -> None:
        try:
            import yaml
        except ImportError:  # pragma: no cover - CI installs PyYAML
            self._problem("PyYAML is not installed; cannot read the configuration (pip install pyyaml)")
            return
        try:
            data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
        except yaml.YAMLError as error:
            self._problem(f"not valid YAML: {error}")
            return
        if not isinstance(data, dict):
            self._problem("must be a mapping with checks, ignore and allow keys")
            return
        unknown = set(data) - {"checks", "ignore", "allow", "mode"}
        if unknown:
            self._problem("unknown keys: " + ", ".join(sorted(unknown)))
        if "checks" in data:
            checks = set(data["checks"] or [])
            bad = checks - set(CHECKS)
            if bad:
                self._problem("unknown checks: " + ", ".join(sorted(bad)))
            self.checks = checks & set(CHECKS)
        for pattern in data.get("ignore") or []:
            self.ignores.append(glob_to_regex(str(pattern)))
        for index, entry in enumerate(data.get("allow") or [], start=1):
            self._add_allow(index, entry, today)

    def _add_allow(self, index: int, entry, today: dt.date) -> None:
        label = f"allow entry {index}"
        if not isinstance(entry, dict):
            self._problem(f"{label} must be a mapping")
            return
        missing = [k for k in ("check", "paths", "values", "reason", "issue", "approved_by", "expires") if not entry.get(k)]
        if missing:
            self._problem(f"{label} is missing {', '.join(missing)} (decision 0005)")
            return
        if entry["check"] not in CHECKS:
            self._problem(f"{label}: unknown check {entry['check']!r}")
            return
        if entry["check"] == "font-host":
            self._problem(f"{label}: third-party font requests cannot be allowlisted (decision 0005)")
            return
        expires = entry["expires"]
        if isinstance(expires, str):
            try:
                expires = dt.date.fromisoformat(expires)
            except ValueError:
                self._problem(f"{label}: expires must be a date (YYYY-MM-DD)")
                return
        if not isinstance(expires, dt.date):
            self._problem(f"{label}: expires must be a date (YYYY-MM-DD)")
            return
        if expires < today:
            self._problem(f"{label} expired on {expires.isoformat()}; its findings apply again")
            return
        if expires > today + dt.timedelta(days=MAX_ALLOW_DAYS):
            self._problem(f"{label}: expires {expires.isoformat()} is more than {MAX_ALLOW_DAYS} days away")
            return
        paths = entry["paths"] if isinstance(entry["paths"], list) else [entry["paths"]]
        values = entry["values"] if isinstance(entry["values"], list) else [entry["values"]]
        self.allow.append(
            {
                "label": label,
                "check": entry["check"],
                "paths": [glob_to_regex(str(p)) for p in paths],
                "values": {normalise_value(str(v)) for v in values},
                "argb_values": {normalise_value(str(v), argb=True) for v in values},
            }
        )

    def ignored(self, rel: str) -> bool:
        return any(rx.match(rel) for rx in self.ignores)

    def allowing(self, finding: Finding) -> str | None:
        for entry in self.allow:
            if entry["check"] != finding.check:
                continue
            if not any(rx.match(finding.path) for rx in entry["paths"]):
                continue
            # One exception can cover both Android XML and CSS paths.
            argb = finding.check == "colour" and Path(finding.path).suffix.lower() in XML_EXT
            values = entry["argb_values"] if argb else entry["values"]
            if "*" in values or normalise_value(finding.value, argb=argb) in values:
                return entry["label"]
        return None


def normalise_value(value: str, argb: bool = False) -> str:
    value = value.strip().lower()
    rgb = parse_colour(value, argb=argb)
    return rgb or value


# ------------------------------------------------------------------ colour parsing


def parse_colour(token: str, argb: bool = False) -> str | None:
    """Return #rrggbb for a hex or functional colour, None if it is not one."""
    token = token.strip()
    if token.startswith("#"):
        digits = token[1:].lower()
        if not re.fullmatch(r"[0-9a-f]{3,8}", digits) or len(digits) not in (3, 4, 6, 8):
            return None
        if len(digits) in (3, 4):
            digits = "".join(ch * 2 for ch in digits)
        if len(digits) == 8 and argb:
            digits = digits[2:]
        return "#" + digits[:6]
    match = FUNC_RE.fullmatch(token)
    if not match:
        return None
    name, args = match.group(1).lower(), match.group(2)
    parts = [p for p in re.split(r"[\s,/]+", args.strip()) if p]
    if len(parts) < 3 or any(p.startswith("var") or p in ("none", "from") for p in parts[:3]):
        return None
    try:
        if name.startswith("rgb"):
            channels = []
            for p in parts[:3]:
                channels.append(float(p[:-1]) * 2.55 if p.endswith("%") else float(p))
            return kitlib.rgb_to_hex(tuple(channels))
        hue = float(re.sub(r"(deg|turn|rad)$", "", parts[0]))
        if parts[0].endswith("turn"):
            hue *= 360
        sat = float(parts[1].rstrip("%")) / 100
        light = float(parts[2].rstrip("%")) / 100
    except ValueError:
        return None
    chroma = (1 - abs(2 * light - 1)) * sat
    x = chroma * (1 - abs((hue / 60) % 2 - 1))
    m = light - chroma / 2
    sector = int((hue % 360) // 60)
    r, g, b = [(chroma, x, 0), (x, chroma, 0), (0, chroma, x), (0, x, chroma), (x, 0, chroma), (chroma, 0, x)][sector]
    return kitlib.rgb_to_hex(((r + m) * 255, (g + m) * 255, (b + m) * 255))


def colours_in_value(value: str, prop: str | None, argb: bool = False):
    """Yield (offset, literal, #rrggbb or None for named colours outside the CSS list)."""
    cleaned = URL_RE.sub(lambda m: " " * len(m.group(0)), value)
    for match in HEX_RE.finditer(cleaned):
        rgb = parse_colour(match.group(0), argb)
        if rgb:
            yield match.start(), match.group(0), rgb
    for match in FUNC_RE.finditer(cleaned):
        rgb = parse_colour(match.group(0))
        if rgb:
            yield match.start(), match.group(0), rgb
    is_colour_prop = prop is not None and (prop in COLOUR_PROPS or prop.endswith("-color"))
    single_word_custom = prop is not None and prop.startswith("--") and re.fullmatch(r"\s*[a-zA-Z]+\s*(!important)?\s*", value)
    if is_colour_prop or single_word_custom:
        for match in WORD_RE.finditer(cleaned):
            word = match.group(1).lower()
            if word in NAMED_COLOURS:
                yield match.start(), match.group(1), NAMED_COLOURS[word]


# Linear Display P3 (D65) to linear sRGB. P3 and sRGB share the sRGB transfer curve.
P3_TO_SRGB = (
    (1.2249401, -0.2249404, 0.0),
    (-0.0420569, 1.0420571, 0.0),
    (-0.0196376, -0.0786361, 1.0982735),
)


def _decode(c: float) -> float:
    sign = -1.0 if c < 0 else 1.0
    c = abs(c)
    return sign * (c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4)


def _encode(c: float) -> float:
    c = max(0.0, min(1.0, c))
    return c * 12.92 if c <= 0.0031308 else 1.055 * c ** (1 / 2.4) - 0.055


def _component(value: object) -> float | None:
    """One Asset Catalog component as a 0-1 float (extended sRGB may go outside 0-1).

    Xcode writes floats with a decimal point ("0.467"), 8-bit values as hex ("0x77")
    or as plain integers ("119"). A plain integer is therefore always 8-bit: "1" is 1/255.
    """
    if isinstance(value, bool):
        return None
    if isinstance(value, float):
        return value
    if isinstance(value, int):
        return value / 255 if 0 <= value <= 255 else None
    if not isinstance(value, str):
        return None
    text = value.strip()
    try:
        if text.lower().startswith("0x"):
            n = int(text, 16)
            return n / 255 if 0 <= n <= 255 else None
        if "." in text or "e" in text.lower():
            return float(text)
        n = int(text, 10)
        return n / 255 if 0 <= n <= 255 else None
    except ValueError:
        return None


def parse_colorset_components(components: dict, space: str = "srgb") -> str | None:
    """Return the sRGB #rrggbb for an Apple Asset Catalog colour, or None if unreadable.

    display-p3 is converted to sRGB; extended-srgb values outside 0-1 are clamped, so an
    out-of-gamut colour is still reported (it can never be a palette colour).
    """
    channels = [_component(components.get(name)) for name in ("red", "green", "blue")]
    if any(c is None for c in channels):
        return None
    rgb = [float(c) for c in channels]  # type: ignore[arg-type]
    if space == "srgb" and any(c < 0.0 or c > 1.0 for c in rgb):
        return None
    if space == "display-p3":
        if any(c < 0.0 or c > 1.0 for c in rgb):
            return None
        linear = [_decode(c) for c in rgb]
        rgb = [_encode(sum(m * v for m, v in zip(row, linear))) for row in P3_TO_SRGB]
    else:
        rgb = [max(0.0, min(1.0, c)) for c in rgb]
    return kitlib.rgb_to_hex(tuple(c * 255.0 for c in rgb))


# ------------------------------------------------------------------ XML tokenization


def _is_xml_name_start(ch: str) -> bool:
    return ch == "_" or ch == ":" or ch.isalpha()


def _skip_xml_declaration(text: str, start: int) -> int:
    """Return the index just past an XML declaration starting at start (e.g. <!DOCTYPE ...>)."""
    i, n = start + 2, len(text)
    bracket_depth = 0
    while i < n:
        ch = text[i]
        if ch in ("\"", "'"):
            end = text.find(ch, i + 1)
            if end < 0:
                return n
            i = end + 1
        elif text.startswith("<!--", i):
            end = text.find("-->", i + 4)
            if end < 0:
                return n
            i = end + 3
        elif text.startswith("<?", i):
            end = text.find("?>", i + 2)
            if end < 0:
                return n
            i = end + 2
        elif ch == "[":
            bracket_depth += 1
            i += 1
        elif ch == "]":
            if bracket_depth > 0:
                bracket_depth -= 1
            i += 1
        elif ch == ">" and bracket_depth == 0:
            return i + 1
        else:
            i += 1
    return n


def _skip_xml_end_tag(text: str, start: int) -> int:
    """Return the index just past an XML end tag starting at start."""
    i, n = start + 2, len(text)
    while i < n:
        ch = text[i]
        if ch == ">":
            return i + 1
        if ch == "<":
            return i
        i += 1
    return n


def _read_xml_quoted(text: str, start: int, attrs: list[tuple[int, str]]) -> int:
    val_start = start + 1
    val_end = text.find(text[start], val_start)
    if val_end < 0:
        if val_start < len(text):
            attrs.append((val_start, text[val_start:]))
        return len(text)
    if val_end > val_start:
        attrs.append((val_start, text[val_start:val_end]))
    return val_end + 1


def _parse_xml_start_tag(text: str, start: int) -> tuple[int, list[tuple[int, str]]]:
    """Parse an XML start tag from start and return (end_index, [(offset, value), ...])."""
    attrs: list[tuple[int, str]] = []
    i, n = start + 2, len(text)
    while i < n and not text[i].isspace() and text[i] not in "/>=<\"'":
        i += 1
    while i < n:
        while i < n and text[i].isspace():
            i += 1
        if i >= n:
            break
        ch = text[i]
        if ch == ">":
            return i + 1, attrs
        if ch == "/":
            if i + 1 < n and text[i + 1] == ">":
                return i + 2, attrs
            i += 1
            continue
        if ch == "<":
            return i, attrs
        if ch in ("\"", "'"):
            i = _read_xml_quoted(text, i, attrs)
            continue
        name_start = i
        while i < n and not text[i].isspace() and text[i] not in "=></\"'":
            i += 1
        if i == name_start:
            i += 1
            continue
        while i < n and text[i].isspace():
            i += 1
        if i < n and text[i] == "=":
            i += 1
            while i < n and text[i].isspace():
                i += 1
            if i < n and text[i] in ("\"", "'"):
                i = _read_xml_quoted(text, i, attrs)
            else:
                val_start = i
                while i < n and not text[i].isspace() and text[i] not in "><\"'":
                    if text[i] == "/" and i + 1 < n and text[i + 1] == ">":
                        break
                    i += 1
                if i > val_start:
                    attrs.append((val_start, text[val_start:i]))
    return n, attrs


def xml_colour_spans(text: str) -> Iterator[tuple[int, str]]:
    """Yield (offset, value) for individual XML text, CDATA and attribute values.

    Comments, processing instructions, declarations and tag syntax are skipped so
    literal markers inside CDATA, processing instructions, declarations or
    attributes cannot hide later colours, and url(...) filtering stays within a
    single XML value while preserving exact source offsets.
    """
    i, n = 0, len(text)
    text_start = 0
    while i < n:
        lt = text.find("<", i)
        if lt < 0:
            break
        if text.startswith("<!--", lt):
            if lt > text_start:
                yield text_start, text[text_start:lt]
            end = text.find("-->", lt + 4)
            i = n if end < 0 else end + 3
            text_start = i
        elif text.startswith("<![CDATA[", lt):
            if lt > text_start:
                yield text_start, text[text_start:lt]
            body_start = lt + 9
            end = text.find("]]>", body_start)
            if end < 0:
                if body_start < n:
                    yield body_start, text[body_start:]
                i = n
            else:
                if end > body_start:
                    yield body_start, text[body_start:end]
                i = end + 3
            text_start = i
        elif text.startswith("<?", lt):
            if lt > text_start:
                yield text_start, text[text_start:lt]
            end = text.find("?>", lt + 2)
            i = n if end < 0 else end + 2
            text_start = i
        elif text.startswith("<!", lt) and lt + 2 < n and (_is_xml_name_start(text[lt + 2]) or text[lt + 2] == "["):
            if lt > text_start:
                yield text_start, text[text_start:lt]
            i = _skip_xml_declaration(text, lt)
            text_start = i
        elif text.startswith("</", lt) and lt + 2 < n and _is_xml_name_start(text[lt + 2]):
            if lt > text_start:
                yield text_start, text[text_start:lt]
            i = _skip_xml_end_tag(text, lt)
            text_start = i
        elif lt + 1 < n and _is_xml_name_start(text[lt + 1]):
            if lt > text_start:
                yield text_start, text[text_start:lt]
            i, attrs = _parse_xml_start_tag(text, lt)
            yield from attrs
            text_start = i
        else:
            i = lt + 1
    if n > text_start:
        yield text_start, text[text_start:]


# ------------------------------------------------------------------ scanning


class Scanner:
    def __init__(self, kit: Kit, config: Config, repo: Path) -> None:
        self.kit, self.config, self.repo = kit, config, repo
        self.findings: list[Finding] = []
        self.has_stylesheets = False
        self.vendored: list[tuple[str, tuple[int, int, int], str]] = []

    def add(self, check: str, path: str, line: int, value: str, message: str) -> None:
        if check in self.config.checks:
            self.findings.append(Finding(check, path, line, value, message))

    # --- colour and font in CSS declarations
    def scan_css(self, rel: str, text: str, base: int, source: str) -> None:
        stripped = re.sub(r"/\*.*?\*/", lambda m: re.sub(r"[^\n]", " ", m.group(0)), text, flags=re.DOTALL)
        if rel.endswith((".scss", ".sass", ".less")):
            stripped = re.sub(r"(?m)^(\s*)//.*$", lambda m: m.group(1) + " " * (len(m.group(0)) - len(m.group(1))), stripped)
        start, i, n = 0, 0, len(stripped)
        while i < n:
            ch = stripped[i]
            if ch in "\"'":
                end = stripped.find(ch, i + 1)
                i = n if end < 0 else end + 1
                continue
            if ch == "{":
                start = i + 1
            elif ch in ";}":
                self.declaration(rel, source, stripped[start:i], base, start)
                start = i + 1
            i += 1
        self.declaration(rel, source, stripped[start:], base, start)

    def declaration(self, rel: str, source: str, decl: str, base: int, offset: int) -> None:
        if ":" not in decl or decl.lstrip().startswith("@"):
            return
        prop, _, value = decl.partition(":")
        prop = prop.strip().lower()
        if not re.fullmatch(r"-{0,2}[a-z][a-z0-9-]*", prop):
            return
        value_offset = offset + decl.index(":") + 1
        for pos, literal, rgb in colours_in_value(value, prop):
            self.colour(rel, source, base, value_offset + pos, literal, rgb)
        if prop == "font-family" or (prop.startswith("--") and "font" in prop and GENERIC_RE.search(value)):
            self.families(rel, source, base, value_offset, value)
        elif prop == "font":
            match = FONT_SIZE_RE.search(value.strip())
            if match:
                self.families(rel, source, base, value_offset, match.group(1))

    def colour(self, rel: str, source: str, base: int, pos: int, literal: str, rgb: str) -> None:
        if rgb in self.kit.palette:
            return
        line = source.count("\n", 0, base + pos) + 1
        self.add("colour", rel, line, literal, f"{literal} is not in the brand palette; {self.kit.nearest(rgb)}")

    def families(self, rel: str, source: str, base: int, pos: int, value: str) -> None:
        if "var(" in value and not re.sub(r"var\([^)]*\)", "", value).strip(" ,"):
            return
        value = re.sub(r"var\([^)]*\)", "", value).replace("!important", "")
        line = source.count("\n", 0, base + pos) + 1
        for raw in value.split(","):
            family = raw.strip().strip("\"'").strip()
            if not family or family.lower() in ALLOWED_FAMILIES:
                continue
            if not re.search(r"[a-zA-Z]", family):
                continue
            self.add("font", rel, line, family, f"font family {family!r} is not a brand family (Space Grotesk, DM Sans, IBM Plex Mono) or a system fallback")

    # --- per file type
    def scan_markup(self, rel: str, text: str) -> None:
        for match in STYLE_BLOCK_RE.finditer(text):
            self.scan_css(rel, match.group(2), match.start(2), text)
        for match in STYLE_ATTR_RE.finditer(text):
            self.scan_css(rel, match.group(1)[1:-1], match.start(1) + 1, text)
        for match in SVG_ATTR_RE.finditer(text):
            value = match.group(2)[1:-1]
            for pos, literal, rgb in colours_in_value(value, match.group(1).lower()):
                self.colour(rel, text, match.start(2) + 1, pos, literal, rgb)
        for match in FONT_ATTR_RE.finditer(text):
            self.families(rel, text, match.start(1) + 1, 0, match.group(1)[1:-1])
        if rel.endswith((".vue", ".svelte", ".astro")):
            for match in SCRIPT_BLOCK_RE.finditer(text):
                self.scan_script(rel, match.group(1), match.start(1), text)

    def scan_script(self, rel: str, text: str, base: int = 0, source: str | None = None) -> None:
        source = text if source is None else source
        if Path(rel).stem.endswith((".test", ".spec")):
            # Mask only the hash so all other colours keep their original positions.
            text = TEST_TITLE_ISSUE_RE.sub(r"\1 ", text)
        for match in STRING_RE.finditer(text):
            body = match.group(0)[1:-1]
            for pos, literal, rgb in colours_in_value(body, None):
                self.colour(rel, source, base + match.start() + 1, pos, literal, rgb)

    def scan_xml(self, rel: str, text: str) -> None:
        for base, span in xml_colour_spans(text):
            for pos, literal, rgb in colours_in_value(span, None, argb=True):
                self.colour(rel, text, base, pos, literal, rgb)

    def scan_colorset(self, rel: str, text: str) -> None:
        try:
            data = json.loads(text)
        except ValueError:
            return
        if not isinstance(data, dict) or not isinstance(data.get("colors"), list):
            return
        search_from = 0
        for entry in data["colors"]:
            if not isinstance(entry, dict):
                continue
            color_obj = entry.get("color")
            if not isinstance(color_obj, dict):
                continue
            space = str(color_obj.get("color-space", "")).strip().lower()
            if space not in COLORSET_SPACES:
                continue
            comps = color_obj.get("components")
            if not isinstance(comps, dict):
                continue
            rgb = parse_colorset_components(comps, space)
            if not rgb:
                continue
            needle = str(comps.get("red", ""))
            pos = text.find(needle, search_from) if needle else -1
            if pos >= 0:
                search_from = pos + len(needle)
            self.colour(rel, text, 0, max(pos, 0), rgb, rgb)

    def scan_font_hosts(self, rel: str, text: str) -> None:
        for match in FONT_HOST_RE.finditer(text):
            line = text.count("\n", 0, match.start()) + 1
            self.add("font-host", rel, line, match.group(0), f"third-party font request {match.group(0)}; self-host the kit's fonts/ instead (decision 0003)")
        for block in FONT_FACE_RE.finditer(text):
            remote = REMOTE_URL_RE.search(block.group(0))
            if remote:
                line = text.count("\n", 0, block.start() + remote.start()) + 1
                self.add("font-host", rel, line, remote.group(0), "@font-face loads a font from another origin; serve it from your own (decision 0003)")

    def scan_header(self, rel: str, text: str) -> None:
        head = "\n".join(text.splitlines()[:3])
        match = HEADER_RE.search(head)
        if match:
            version = tuple(int(match.group(i)) for i in (1, 2, 3))
            self.vendored.append((rel, version, match.group(4)))

    def scan_logo(self, rel: str, path: Path) -> None:
        stem = path.name.rsplit(".", 1)[0]
        if not LOGO_NAME_RE.search(stem):
            return
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        if digest in self.kit.logo_current:
            return
        if digest in self.kit.logo_retired:
            self.add("logo", rel, 1, path.name, f"outdated copy of the kit's {self.kit.logo_retired[digest]}; replace it with the current file from logo/")
        else:
            self.add("logo", rel, 1, path.name, "logo-like file that is not a current kit logo file (checksum mismatch); copy the file from the kit's logo/ unchanged, or rename it if it is not a logo")

    def scan_file(self, rel: str, path: Path) -> bool:
        suffix = path.suffix.lower()
        is_colorset = rel.lower().endswith(COLORSET_SUFFIX)
        if suffix in LOGO_EXT:
            self.scan_logo(rel, path)
        text_kinds = CSS_EXT | MARKUP_EXT | SVG_EXT | SCRIPT_EXT | XML_EXT
        if suffix not in text_kinds and not is_colorset:
            return suffix in LOGO_EXT
        try:
            if path.stat().st_size > MAX_FILE_BYTES:
                return False
            text = path.read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError):
            return False
        if self.is_kit_file(text):
            self.scan_header(rel, text)
            return True
        if is_colorset:
            self.scan_colorset(rel, text)
            return True
        if suffix in CSS_EXT:
            self.has_stylesheets = True
            self.scan_css(rel, text, 0, text)
        elif suffix in MARKUP_EXT or suffix in SVG_EXT:
            self.scan_markup(rel, text)
        elif suffix in SCRIPT_EXT:
            self.scan_script(rel, text)
        elif suffix in XML_EXT:
            self.scan_xml(rel, text)
        if suffix != ".xml":
            self.scan_font_hosts(rel, text)
        return True

    @staticmethod
    def is_kit_file(text: str) -> bool:
        return bool(HEADER_RE.search("\n".join(text.splitlines()[:3])))

    # --- repository-level checks
    def finish(self) -> None:
        current = self.kit.version_tuple
        found_tokens = False
        for rel, version, kind in self.vendored:
            if kind.endswith("tokens.css"):
                found_tokens = True
            if version < current:
                text = ".".join(map(str, version))
                behind_major = version[0] < current[0]
                finding = Finding(
                    "tokens-pin",
                    rel,
                    1,
                    f"v{text}",
                    f"vendored {kind} is from kit v{text}; the current release is v{self.kit.version}"
                    + (" (a major version behind)" if behind_major else ""),
                    level="error" if behind_major else "warning",
                )
                if "tokens-pin" in self.config.checks:
                    self.findings.append(finding)
        if self.has_stylesheets and not found_tokens:
            self.add("tokens-pin", ".", 1, "tokens.css", "the repository has stylesheets but no vendored copy of the kit's tokens/tokens.css (keep its header line)")
        agents = self.repo / "AGENTS.md"
        if not agents.exists():
            self.add("agents", "AGENTS.md", 1, "AGENTS.md", "no AGENTS.md at the repository root; add one with the kit's 'Brand and styling' section (templates/AGENTS-section.md)")
        else:
            text = agents.read_text(encoding="utf-8", errors="replace")
            heading = AGENTS_HEADING_RE.search(text)
            if not heading:
                self.add("agents", "AGENTS.md", 1, "Brand and styling", "AGENTS.md has no 'Brand and styling' section; copy it from the kit's templates/AGENTS-section.md")
            elif KIT_REPO not in text[heading.start():]:
                line = text.count("\n", 0, heading.start()) + 1
                self.add("agents", "AGENTS.md", line, "Brand and styling", f"the 'Brand and styling' section does not link to https://{KIT_REPO}")


def list_files(repo: Path) -> list[str]:
    try:
        output = subprocess.run(
            ["git", "-C", str(repo), "ls-files", "-z", "--cached", "--others", "--exclude-standard"],
            check=True,
            capture_output=True,
        ).stdout
        files = [f for f in output.decode("utf-8", "replace").split("\0") if f]
        if files:
            return files
    except (OSError, subprocess.CalledProcessError):
        pass
    result = []
    for dirpath, dirnames, filenames in os.walk(repo):
        dirnames[:] = [d for d in dirnames if d not in (".git", "node_modules")]
        for name in filenames:
            result.append(os.path.relpath(os.path.join(dirpath, name), repo).replace(os.sep, "/"))
    return result


def run(repo: Path, kit_root: Path, mode: str, config_path: Path | None, today: dt.date | None = None) -> Report:
    today = today or dt.date.today()
    kit = Kit(kit_root)
    if config_path is None:
        candidate = repo / ".brand-check.yml"
        config_path = candidate if candidate.exists() else None
    config = Config(config_path, today)
    scanner = Scanner(kit, config, repo)
    report = Report(mode=mode, kit_version=kit.version)
    for rel in sorted(list_files(repo)):
        if config.ignored(rel):
            continue
        path = repo / rel
        if not path.is_file() or path.is_symlink():
            continue
        if scanner.scan_file(rel, path):
            report.files_scanned += 1
    scanner.finish()
    for finding in scanner.findings:
        finding.allowed_by = config.allowing(finding)
        if mode == "warn":
            finding.level = "warning"
    report.findings = scanner.findings
    report.config_problems = config.problems
    for problem in report.config_problems:
        problem.level = "warning" if mode == "warn" else "error"
    return report


# ------------------------------------------------------------------ output


def escape_annotation(text: str) -> str:
    return text.replace("%", "%25").replace("\r", "%0D").replace("\n", "%0A")


def summary_markdown(report: Report) -> str:
    active = [f for f in report.findings if not f.allowed_by]
    allowed = [f for f in report.findings if f.allowed_by]
    lines = [
        "## brand-check",
        "",
        f"Mode **{report.mode}**, brand kit **v{report.kit_version}**, {report.files_scanned} files scanned.",
        "",
        "| Check | Findings | Allowlisted |",
        "| --- | ---: | ---: |",
    ]
    for check in CHECKS:
        lines.append(f"| `{check}` | {sum(f.check == check for f in active)} | {sum(f.check == check for f in allowed)} |")
    if report.config_problems:
        lines.append(f"| `config` | {len(report.config_problems)} | 0 |")
    lines.append("")
    if report.mode == "warn" and (active or report.config_problems):
        lines.append("Warn mode: these findings do not fail the job yet (decision 0005).")
        lines.append("")
    shown = (report.config_problems + active)[:40]
    if shown:
        lines += ["| File | Line | Check | Finding |", "| --- | ---: | --- | --- |"]
        for f in shown:
            message = f.message.replace("|", "\\|")
            lines.append(f"| `{f.path}` | {f.line} | `{f.check}` | {message} |")
        extra = len(report.config_problems) + len(active) - len(shown)
        if extra > 0:
            lines.append(f"\n…and {extra} more; see the brand-check-report artifact.")
    else:
        lines.append("No findings. ✓")
    lines.append("")
    lines.append("Brand kit: https://github.com/Pick-Your-AI/pick-your-ai-brand-kit")
    return "\n".join(lines) + "\n"


def print_findings(report: Report, fmt: str) -> None:
    items = report.config_problems + [f for f in report.findings if not f.allowed_by]
    if fmt == "github":
        for f in items[:MAX_ANNOTATIONS]:
            kind = "error" if f.level == "error" else "warning"
            print(f"::{kind} file={f.path},line={f.line},title=brand-check {f.check}::{escape_annotation(f.message)}")
        if len(items) > MAX_ANNOTATIONS:
            print(f"::notice title=brand-check::{len(items) - MAX_ANNOTATIONS} more findings in the job summary and report artifact")
    else:
        for f in items:
            print(f"{f.path}:{f.line}: {f.level} [{f.check}] {f.message}")
    counts = {check: sum(1 for f in items if f.check == check) for check in CHECKS + ("config",)}
    total = sum(counts.values())
    allowed = sum(1 for f in report.findings if f.allowed_by)
    detail = ", ".join(f"{check} {n}" for check, n in counts.items() if n)
    print(f"brand-check v{report.kit_version} ({report.mode}): {total} findings" + (f" ({detail})" if detail else "") + f", {allowed} allowlisted, {report.files_scanned} files scanned")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--repo", default=".", help="repository to check (default: current directory)")
    parser.add_argument("--kit", default=str(kitlib.KIT_ROOT), help="brand kit checkout (default: this script's kit)")
    parser.add_argument("--mode", choices=("warn", "enforce"), default="warn")
    parser.add_argument("--config", help="configuration file (default: <repo>/.brand-check.yml)")
    parser.add_argument("--format", choices=("text", "github"), default="text")
    parser.add_argument("--summary", help="append a Markdown summary to this file (for $GITHUB_STEP_SUMMARY)")
    parser.add_argument("--json", help="write every finding to this JSON file")
    args = parser.parse_args(argv)

    repo = Path(args.repo).resolve()
    report = run(repo, Path(args.kit).resolve(), args.mode, Path(args.config) if args.config else None)
    print_findings(report, args.format)
    if args.summary:
        with open(args.summary, "a", encoding="utf-8") as handle:
            handle.write(summary_markdown(report))
    if args.json:
        payload = {
            "mode": report.mode,
            "kit_version": report.kit_version,
            "files_scanned": report.files_scanned,
            "config_problems": [asdict(f) for f in report.config_problems],
            "findings": [asdict(f) for f in report.findings],
        }
        Path(args.json).write_text(json.dumps(payload, indent=2), encoding="utf-8")
    if args.mode == "enforce":
        errors = [f for f in report.findings if not f.allowed_by and f.level == "error"] + report.config_problems
        return 1 if errors else 0
    return 0


if __name__ == "__main__":
    sys.exit(main())
