"""Shared helpers for the Pick Your AI brand kit scripts (standard library only).

Loads tokens/tokens.json, resolves {alias} references, validates the W3C Design Tokens
structure used by the kit, and implements the WCAG 2.x contrast maths and CIEDE2000
colour distance used by the build, the kit self-check and brand-check.
"""

from __future__ import annotations

import json
import math
import re
from pathlib import Path

KIT_ROOT = Path(__file__).resolve().parent.parent
TOKENS_PATH = KIT_ROOT / "tokens" / "tokens.json"
VENDOR = "ai.pickyour.kit"
THEMES = ("dark", "light")

TOKEN_TYPES = {
    "color",
    "dimension",
    "fontFamily",
    "fontWeight",
    "duration",
    "cubicBezier",
    "number",
    "shadow",
}
HEX_RE = re.compile(r"^#(?:[0-9a-f]{6}|[0-9a-f]{8})$")
DIMENSION_RE = re.compile(r"^-?\d+(?:\.\d+)?(?:px|rem|em)$")
DURATION_RE = re.compile(r"^\d+(?:\.\d+)?ms$")
ALIAS_RE = re.compile(r"^\{([^{}]+)\}$")


class TokenError(ValueError):
    """Raised when tokens.json is not valid for the kit."""


def load_tokens(path: Path = TOKENS_PATH) -> dict:
    with path.open(encoding="utf-8") as handle:
        return json.load(handle)


def kit_version(tokens: dict) -> str:
    return tokens["$extensions"][VENDOR]["version"]


def iter_tokens(node: dict, path: tuple = (), inherited_type: str | None = None):
    """Yield (path, token, type) for every token (an object with $value)."""
    group_type = node.get("$type", inherited_type)
    for key, child in node.items():
        if key.startswith("$") or not isinstance(child, dict):
            continue
        child_type = child.get("$type", group_type)
        if "$value" in child:
            yield path + (key,), child, child_type
        else:
            yield from iter_tokens(child, path + (key,), child_type)


def lookup(tokens: dict, dotted: str) -> dict:
    node = tokens
    for part in dotted.split("."):
        if not isinstance(node, dict) or part not in node:
            raise TokenError(f"alias {{{dotted}}} does not resolve")
        node = node[part]
    if "$value" not in node:
        raise TokenError(f"alias {{{dotted}}} points at a group, not a token")
    return node


def resolve(tokens: dict, value, seen: tuple = ()):
    if isinstance(value, str):
        match = ALIAS_RE.match(value)
        if match:
            target = match.group(1)
            if target in seen:
                raise TokenError("alias cycle: " + " -> ".join(seen + (target,)))
            return resolve(tokens, lookup(tokens, target)["$value"], seen + (target,))
    return value


def validate(tokens: dict) -> list[str]:
    """Return a list of problems; an empty list means tokens.json is valid."""
    problems: list[str] = []
    ext = tokens.get("$extensions", {}).get(VENDOR)
    if not ext:
        problems.append(f"missing $extensions.{VENDOR}")
    elif not re.match(r"^\d+\.\d+\.\d+$", str(ext.get("version", ""))):
        problems.append("$extensions version must be MAJOR.MINOR.PATCH")
    for required in ("palette", "theme", "font", "space", "radius", "shadow", "focus", "motion"):
        if required not in tokens:
            problems.append(f"missing top-level group '{required}'")
    for path, token, token_type in iter_tokens(tokens):
        name = ".".join(path)
        if token_type not in TOKEN_TYPES:
            problems.append(f"{name}: missing or unknown $type ({token_type!r})")
            continue
        try:
            value = resolve(tokens, token["$value"])
        except TokenError as error:
            problems.append(f"{name}: {error}")
            continue
        problem = _check_value(token_type, value)
        if problem:
            problems.append(f"{name}: {problem}")
    if not problems:
        dark = {p for p, _, _ in iter_tokens(tokens["theme"]["dark"])}
        light = {p for p, _, _ in iter_tokens(tokens["theme"]["light"])}
        for missing in sorted(dark - light):
            problems.append(f"theme.light is missing {'.'.join(missing)}")
        for missing in sorted(light - dark):
            problems.append(f"theme.dark is missing {'.'.join(missing)}")
        for path, token, _ in iter_tokens(tokens["theme"]):
            if not ALIAS_RE.match(str(token["$value"])) or not token["$value"].startswith("{palette."):
                problems.append(f"theme.{'.'.join(path)}: theme colours must alias a palette colour")
    return problems


def _check_value(token_type: str, value) -> str | None:
    if token_type == "color":
        return None if isinstance(value, str) and HEX_RE.match(value) else f"colour must be lowercase #rrggbb or #rrggbbaa, got {value!r}"
    if token_type == "dimension":
        return None if isinstance(value, str) and DIMENSION_RE.match(value) else f"dimension must be a number with px, rem or em, got {value!r}"
    if token_type == "duration":
        return None if isinstance(value, str) and DURATION_RE.match(value) else f"duration must be in ms, got {value!r}"
    if token_type == "fontFamily":
        ok = isinstance(value, str) or (isinstance(value, list) and value and all(isinstance(v, str) for v in value))
        return None if ok else "fontFamily must be a string or a list of strings"
    if token_type == "fontWeight":
        return None if isinstance(value, int) and 1 <= value <= 1000 else "fontWeight must be 1-1000"
    if token_type == "number":
        return None if isinstance(value, (int, float)) else "number expected"
    if token_type == "cubicBezier":
        ok = isinstance(value, list) and len(value) == 4 and all(isinstance(v, (int, float)) for v in value)
        return None if ok and 0 <= value[0] <= 1 and 0 <= value[2] <= 1 else "cubicBezier must be [x1, y1, x2, y2] with x in 0-1"
    if token_type == "shadow":
        if not isinstance(value, dict):
            return "shadow must be an object"
        for key in ("color", "offsetX", "offsetY", "blur", "spread"):
            if key not in value:
                return f"shadow is missing {key}"
        if not HEX_RE.match(value["color"]):
            return "shadow colour must be hex"
        for key in ("offsetX", "offsetY", "blur", "spread"):
            if not DIMENSION_RE.match(value[key]):
                return f"shadow {key} must be a dimension"
        return None
    return "unsupported type"


def theme_colours(tokens: dict, theme: str) -> dict[str, str]:
    """Map 'color.text' style names to resolved hex values for one theme."""
    result = {}
    for path, token, _ in iter_tokens(tokens["theme"][theme]):
        result[".".join(path)] = resolve(tokens, token["$value"])
    return result


def palette(tokens: dict) -> dict[str, str]:
    """Map 'teal.700' style names to hex values."""
    return {".".join(path): token["$value"] for path, token, _ in iter_tokens(tokens["palette"])}


def palette_rgb_set(tokens: dict) -> set[str]:
    """All palette colours as lowercase #rrggbb (alpha ignored)."""
    return {value[:7].lower() for value in palette(tokens).values()}


def palette_names_by_hex(tokens: dict) -> dict[str, list[str]]:
    names: dict[str, list[str]] = {}
    for name, value in palette(tokens).items():
        names.setdefault(value[:7].lower(), []).append(name)
    for theme in THEMES:
        for name, value in theme_colours(tokens, theme).items():
            css = "--" + name.replace(".", "-")
            entry = f"{css} ({theme})"
            names.setdefault(value[:7].lower(), []).append(entry)
    return names


# ---------------------------------------------------------------- colour maths


def hex_to_rgb(value: str) -> tuple[int, int, int]:
    value = value.lstrip("#")
    if len(value) in (3, 4):
        value = "".join(ch * 2 for ch in value[:3])
    return int(value[0:2], 16), int(value[2:4], 16), int(value[4:6], 16)


def rgb_to_hex(rgb: tuple[int, int, int]) -> str:
    return "#" + "".join(f"{max(0, min(255, round(c))):02x}" for c in rgb)


def _linear(channel: int) -> float:
    c = channel / 255
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def luminance(value: str) -> float:
    r, g, b = hex_to_rgb(value)
    return 0.2126 * _linear(r) + 0.7152 * _linear(g) + 0.0722 * _linear(b)


def contrast(fg: str, bg: str) -> float:
    lighter, darker = sorted((luminance(fg), luminance(bg)), reverse=True)
    return (lighter + 0.05) / (darker + 0.05)


def _to_lab(value: str) -> tuple[float, float, float]:
    r, g, b = (_linear(c) for c in hex_to_rgb(value))
    x = (0.4124564 * r + 0.3575761 * g + 0.1804375 * b) / 0.95047
    y = 0.2126729 * r + 0.7151522 * g + 0.0721750 * b
    z = (0.0193339 * r + 0.1191920 * g + 0.9503041 * b) / 1.08883

    def f(t: float) -> float:
        return t ** (1 / 3) if t > 216 / 24389 else (24389 / 27 * t + 16) / 116

    fx, fy, fz = f(x), f(y), f(z)
    return 116 * fy - 16, 500 * (fx - fy), 200 * (fy - fz)


def delta_e(a: str, b: str) -> float:
    """CIEDE2000 colour difference between two hex colours."""
    l1, a1, b1 = _to_lab(a)
    l2, a2, b2 = _to_lab(b)
    c1, c2 = math.hypot(a1, b1), math.hypot(a2, b2)
    c_bar = (c1 + c2) / 2
    g = 0.5 * (1 - math.sqrt(c_bar**7 / (c_bar**7 + 25**7)))
    a1p, a2p = (1 + g) * a1, (1 + g) * a2
    c1p, c2p = math.hypot(a1p, b1), math.hypot(a2p, b2)
    h1p = math.degrees(math.atan2(b1, a1p)) % 360
    h2p = math.degrees(math.atan2(b2, a2p)) % 360
    dl, dc = l2 - l1, c2p - c1p
    if c1p * c2p == 0:
        dh = 0.0
    elif abs(h2p - h1p) <= 180:
        dh = h2p - h1p
    elif h2p - h1p > 180:
        dh = h2p - h1p - 360
    else:
        dh = h2p - h1p + 360
    dH = 2 * math.sqrt(c1p * c2p) * math.sin(math.radians(dh / 2))
    l_bar, c_bar_p = (l1 + l2) / 2, (c1p + c2p) / 2
    if c1p * c2p == 0:
        h_bar = h1p + h2p
    elif abs(h1p - h2p) <= 180:
        h_bar = (h1p + h2p) / 2
    elif h1p + h2p < 360:
        h_bar = (h1p + h2p + 360) / 2
    else:
        h_bar = (h1p + h2p - 360) / 2
    t = (
        1
        - 0.17 * math.cos(math.radians(h_bar - 30))
        + 0.24 * math.cos(math.radians(2 * h_bar))
        + 0.32 * math.cos(math.radians(3 * h_bar + 6))
        - 0.20 * math.cos(math.radians(4 * h_bar - 63))
    )
    sl = 1 + 0.015 * (l_bar - 50) ** 2 / math.sqrt(20 + (l_bar - 50) ** 2)
    sc = 1 + 0.045 * c_bar_p
    sh = 1 + 0.015 * c_bar_p * t
    rt = -2 * math.sqrt(c_bar_p**7 / (c_bar_p**7 + 25**7)) * math.sin(
        math.radians(60 * math.exp(-(((h_bar - 275) / 25) ** 2)))
    )
    return math.sqrt((dl / sl) ** 2 + (dc / sc) ** 2 + (dH / sh) ** 2 + rt * (dc / sc) * (dH / sh))


def contrast_rows(tokens: dict) -> list[dict]:
    """Evaluate every configured contrast pair in both themes."""
    rows = []
    pairs = tokens["$extensions"][VENDOR]["contrast"]
    for theme in THEMES:
        colours = theme_colours(tokens, theme)
        for group in pairs:
            for fg in group["fg"]:
                for bg in group["bg"]:
                    if fg not in colours or bg not in colours:
                        raise TokenError(f"contrast pair {fg} on {bg} names an unknown token")
                    ratio = contrast(colours[fg], colours[bg])
                    rows.append(
                        {
                            "theme": theme,
                            "fg": fg,
                            "bg": bg,
                            "fg_hex": colours[fg],
                            "bg_hex": colours[bg],
                            "ratio": ratio,
                            "min": group["min"],
                            "use": group["use"],
                            # WCAG thresholds are not rounded: 4.499:1 fails 4.5:1.
                            "pass": ratio >= group["min"],
                        }
                    )
    return rows


def css_name(dotted: str) -> str:
    return "--" + dotted.replace(".", "-")
