"""Generate the logo files from the canonical mark and Space Grotesk outlines.

The mark's geometry is copied from logo/favicon.svg, which stays byte-for-byte the
original. The wordmark "Pick Your AI" is shaped with HarfBuzz (kerning on) from
fonts/space-grotesk-var.woff2 at weight 700 with -0.03 em tracking, and written as
outlines so no logo file depends on an installed font (decision 0002).

Writes logo/*.svg, logo/png/*.png (rsvg-convert), logo/favicon.ico (ImageMagick) and
logo/checksums.txt.

Requires: pip install -r scripts/requirements-logo.txt, rsvg-convert (librsvg) and ImageMagick.
Usage:
  python scripts/build_logo.py                 regenerate everything
  python scripts/build_logo.py --checksums     only rewrite logo/checksums.txt
"""

from __future__ import annotations

import argparse
import hashlib
import io
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LOGO = ROOT / "logo"
PNG = LOGO / "png"
FONT = ROOT / "fonts" / "space-grotesk-var.woff2"

# Canonical mark (logo/favicon.svg): 32-unit tile.
TILE, RADIUS = 32, 7
P_PATH = "M9 23V9h7a5 5 0 0 1 0 10h-3v4z"
P_STROKE = 3
DOT = (23, 22, 2.5)

TEAL, WHITE, AMBER = "#0f766e", "#ffffff", "#fbbf24"
NAVY = "#080e16"
VARIANTS = {
    # name: (tile style, "Pick Your" colour, "AI" colour)
    "on-dark": ("colour", "#eaf2f3", "#69e5bd"),
    "on-light": ("colour", "#12302e", "#13775e"),
    "mono-navy": (NAVY, NAVY, NAVY),
    "mono-white": (WHITE, WHITE, WHITE),
}

WORDMARK = "Pick Your AI"
ACCENT_FROM = WORDMARK.index("AI")
TRACKING_EM = -0.03
WEIGHT = 700

# Lockup proportions, as fractions of the mark height (decision 0002).
H_FONT, H_GAP = 0.62, 0.32
S_FONT, S_GAP = 0.45, 0.25

CHECKSUM_EXCLUDE = {"README.md", "checksums.txt", "retired-checksums.txt"}


def fmt(n: float) -> str:
    text = f"{n:.2f}".rstrip("0").rstrip(".")
    return "0" if text in ("-0", "") else text


class Wordmark:
    """Outlines of WORDMARK at a given size, positioned in SVG coordinates."""

    def __init__(self) -> None:
        import uharfbuzz as hb
        from fontTools.ttLib import TTFont
        from fontTools.varLib import instancer

        font = TTFont(FONT)
        instancer.instantiateVariableFont(font, {"wght": WEIGHT}, inplace=True)
        font.flavor = None
        data = io.BytesIO()
        font.save(data)
        self.font = TTFont(io.BytesIO(data.getvalue()))
        self.upem = self.font["head"].unitsPerEm
        self.cap_height = self.font["OS/2"].sCapHeight
        self.glyph_set = self.font.getGlyphSet()
        order = self.font.getGlyphOrder()

        face = hb.Face(hb.Blob(data.getvalue()))
        hb_font = hb.Font(face)
        buf = hb.Buffer()
        buf.add_str(WORDMARK)
        buf.guess_segment_properties()
        hb.shape(hb_font, buf, {"kern": True, "liga": True})
        tracking = TRACKING_EM * self.upem
        self.glyphs = []  # (glyph name, x, y, char index) in font units
        pen_x = 0.0
        infos, positions = buf.glyph_infos, buf.glyph_positions
        for i, (info, pos) in enumerate(zip(infos, positions)):
            self.glyphs.append((order[info.codepoint], pen_x + pos.x_offset, pos.y_offset, info.cluster))
            pen_x += pos.x_advance + (tracking if i < len(infos) - 1 else 0)
        self.advance = pen_x

    def bounds(self) -> tuple[float, float, float, float]:
        """Ink bounds (xMin, yMin, xMax, yMax) in font units, y up."""
        from fontTools.pens.boundsPen import BoundsPen

        box = [float("inf"), float("inf"), float("-inf"), float("-inf")]
        for name, x, y, _ in self.glyphs:
            pen = BoundsPen(self.glyph_set)
            self.glyph_set[name].draw(pen)
            if pen.bounds:
                x0, y0, x1, y1 = pen.bounds
                box = [min(box[0], x0 + x), min(box[1], y0 + y), max(box[2], x1 + x), max(box[3], y1 + y)]
        return tuple(box)

    def paths(self, size: float, left: float, baseline: float) -> tuple[str, str]:
        """SVG path data for the plain part and the accented "AI" part."""
        from fontTools.pens.svgPathPen import SVGPathPen
        from fontTools.pens.transformPen import TransformPen

        scale = size / self.upem
        parts = {False: [], True: []}
        for name, x, y, cluster in self.glyphs:
            pen = SVGPathPen(self.glyph_set, ntos=fmt)
            transform = (scale, 0, 0, -scale, left + x * scale, baseline - y * scale)
            self.glyph_set[name].draw(TransformPen(pen, transform))
            data = pen.getCommands()
            if data:
                parts[cluster >= ACCENT_FROM].append(data)
        return "".join(parts[False]), "".join(parts[True])


def mark_group(style: str, x: float, y: float, size: float) -> tuple[str, str]:
    """Return (defs, group) drawing the mark at (x, y) with the given height."""
    scale = size / TILE
    transform = f'transform="translate({fmt(x)} {fmt(y)}) scale({fmt(scale) if scale != 1 else 1})"'
    if style == "colour":
        body = (
            f'<rect width="{TILE}" height="{TILE}" rx="{RADIUS}" fill="{TEAL}"/>'
            f'<path d="{P_PATH}" fill="none" stroke="{WHITE}" stroke-width="{P_STROKE}" stroke-linejoin="round"/>'
            f'<circle cx="{DOT[0]}" cy="{DOT[1]}" r="{DOT[2]}" fill="{AMBER}"/>'
        )
        return "", f"<g {transform}>{body}</g>"
    mask_id = f"pya-mark-cutout-{'white' if style == WHITE else 'navy'}"
    defs = (
        f'<mask id="{mask_id}" maskUnits="userSpaceOnUse" x="0" y="0" width="{TILE}" height="{TILE}">'
        f'<rect width="{TILE}" height="{TILE}" fill="#ffffff"/>'
        f'<path d="{P_PATH}" fill="none" stroke="#000000" stroke-width="{P_STROKE}" stroke-linejoin="round"/>'
        f'<circle cx="{DOT[0]}" cy="{DOT[1]}" r="{DOT[2]}" fill="#000000"/></mask>'
    )
    body = f'<rect width="{TILE}" height="{TILE}" rx="{RADIUS}" fill="{style}" mask="url(#{mask_id})"/>'
    return defs, f"<g {transform}>{body}</g>"


def svg(width: float, height: float, title: str, defs: str, body: str) -> str:
    defs_block = f"<defs>{defs}</defs>" if defs else ""
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{fmt(width)}" height="{fmt(height)}" '
        f'viewBox="0 0 {fmt(width)} {fmt(height)}" role="img" aria-label="{title}">'
        f"<title>{title}</title>{defs_block}{body}</svg>\n"
    )


def build_mark(variant: str) -> str:
    style = VARIANTS[variant][0]
    defs, group = mark_group(style, 0, 0, TILE)
    return svg(TILE, TILE, "Pick Your AI", defs, group)


def build_horizontal(word: Wordmark, variant: str) -> str:
    style, plain_colour, accent_colour = VARIANTS[variant]
    size = H_FONT * TILE
    left = TILE + H_GAP * TILE
    scale = size / word.upem
    baseline = TILE / 2 + word.cap_height * scale / 2
    plain, accent = word.paths(size, left, baseline)
    x0, y0, x1, y1 = word.bounds()
    width = left + x1 * scale
    top, bottom = baseline - y1 * scale, baseline - y0 * scale
    if top < 0 or bottom > TILE:
        raise SystemExit(f"wordmark ink ({top:.2f}..{bottom:.2f}) leaves the mark height")
    defs, group = mark_group(style, 0, 0, TILE)
    body = group + f'<path fill="{plain_colour}" d="{plain}"/><path fill="{accent_colour}" d="{accent}"/>'
    return svg(width, TILE, "Pick Your AI", defs, body)


def build_stacked(word: Wordmark, variant: str) -> str:
    style, plain_colour, accent_colour = VARIANTS[variant]
    size = S_FONT * TILE
    scale = size / word.upem
    x0, y0, x1, y1 = word.bounds()
    text_width = (x1 - x0) * scale
    width = max(TILE, text_width)
    cap_top = TILE + S_GAP * TILE
    baseline = cap_top + word.cap_height * scale
    left = (width - text_width) / 2 - x0 * scale
    plain, accent = word.paths(size, left, baseline)
    height = baseline - y0 * scale
    defs, group = mark_group(style, (width - TILE) / 2, 0, TILE)
    body = group + f'<path fill="{plain_colour}" d="{plain}"/><path fill="{accent_colour}" d="{accent}"/>'
    return svg(width, height, "Pick Your AI", defs, body)


def render_png(source: Path, target: Path, height: int) -> None:
    rsvg = shutil.which("rsvg-convert")
    if not rsvg:
        raise SystemExit("rsvg-convert not found (install librsvg2-bin)")
    subprocess.run([rsvg, "--height", str(height), "--keep-aspect-ratio", "-o", str(target), str(source)], check=True)


def write_checksums() -> None:
    lines = []
    for path in sorted(LOGO.rglob("*")):
        if path.is_file() and path.name not in CHECKSUM_EXCLUDE:
            digest = hashlib.sha256(path.read_bytes()).hexdigest()
            lines.append(f"{digest}  {path.relative_to(LOGO).as_posix()}")
    header = "# SHA-256 of every logo file (sha256sum format). brand-check uses these to spot stale copies.\n"
    (LOGO / "checksums.txt").write_text(header + "\n".join(lines) + "\n", encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--checksums", action="store_true", help="only rewrite logo/checksums.txt")
    args = parser.parse_args()
    if args.checksums:
        write_checksums()
        return 0

    word = Wordmark()
    PNG.mkdir(exist_ok=True)
    outputs = {
        "mark.svg": build_mark("on-dark"),
        "mark-mono-navy.svg": build_mark("mono-navy"),
        "mark-mono-white.svg": build_mark("mono-white"),
    }
    for variant in VARIANTS:
        outputs[f"lockup-horizontal-{variant}.svg"] = build_horizontal(word, variant)
        outputs[f"lockup-stacked-{variant}.svg"] = build_stacked(word, variant)
    for name, content in outputs.items():
        (LOGO / name).write_text(content, encoding="utf-8")

    for old in PNG.glob("*.png"):
        old.unlink()
    for size in (16, 32, 48, 64, 128, 180, 192, 256, 512, 1024):
        render_png(LOGO / "mark.svg", PNG / f"mark-{size}.png", size)
    for variant in ("mono-navy", "mono-white"):
        render_png(LOGO / f"mark-{variant}.svg", PNG / f"mark-{variant}-512.png", 512)
    convert = shutil.which("magick") or shutil.which("convert")
    if not convert:
        raise SystemExit("ImageMagick (magick or convert) is needed for favicon.ico")
    subprocess.run([convert, *(str(PNG / f"mark-{s}.png") for s in (16, 32, 48)), str(LOGO / "favicon.ico")], check=True)
    for variant in ("on-dark", "on-light"):
        for height in (64, 256):
            render_png(LOGO / f"lockup-horizontal-{variant}.svg", PNG / f"lockup-horizontal-{variant}-{height}.png", height)
        for height in (256, 1024):
            render_png(LOGO / f"lockup-stacked-{variant}.svg", PNG / f"lockup-stacked-{variant}-{height}.png", height)
    write_checksums()
    print(f"wrote {len(outputs)} SVG files, {len(list(PNG.glob('*.png')))} PNG files and logo/checksums.txt")
    return 0


if __name__ == "__main__":
    sys.exit(main())
