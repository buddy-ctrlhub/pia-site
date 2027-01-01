#!/usr/bin/env python3
"""Trace Pia's original pixel frames into faithful pixel-rectangle SVG.

The old frames are the artwork. Nothing is redrawn: each frame is reduced
to a 128x128 pixel grid, colours are quantised, and horizontal runs of the
same colour become one SVG path per colour. The result is the same dove,
as a vector. Transparent PNGs are exported from the same grid.
"""
from pathlib import Path
from PIL import Image
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
PIA = ROOT / "assets" / "pia"
FRAMES = ["idle", "blink", "talk", "waving", "celebrating",
          "sleeping", "ringing", "thinking"]
GRID = 128
COLORS = 72


def grid_image(name):
    im = Image.open(PIA / f"{name}.webp").convert("RGBA")
    small = im.resize((GRID, GRID), Image.LANCZOS)
    alpha = np.asarray(small)[:, :, 3]
    # Quantise colours only where the dove actually is.
    rgb = small.convert("RGB").quantize(colors=COLORS, method=Image.MEDIANCUT)
    pal = rgb.getpalette()
    idx = np.asarray(rgb)
    return idx, alpha, pal


def svg_for(name):
    idx, alpha, pal = grid_image(name)
    solid = alpha > 96
    paths = {}
    for y in range(GRID):
        x = 0
        while x < GRID:
            if not solid[y, x]:
                x += 1
                continue
            c = int(idx[y, x])
            x0 = x
            while x < GRID and solid[y, x] and int(idx[y, x]) == c:
                x += 1
            w = x - x0
            paths.setdefault(c, []).append(f"M{x0} {y}h{w}v1h{-w}z")
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {GRID} {GRID}" '
             f'shape-rendering="crispEdges" role="img" aria-label="Pia">']
    for c, d in sorted(paths.items()):
        r, g, b = pal[c * 3:c * 3 + 3]
        parts.append(f'<path fill="#{r:02x}{g:02x}{b:02x}" d="{"".join(d)}"/>')
    parts.append("</svg>")
    return "".join(parts)


def png_for(name, size):
    idx, alpha, pal = grid_image(name)
    rgba = np.zeros((GRID, GRID, 4), dtype=np.uint8)
    for c in range(COLORS):
        mask = idx == c
        rgba[mask, 0], rgba[mask, 1], rgba[mask, 2] = pal[c * 3:c * 3 + 3]
    rgba[:, :, 3] = np.where(alpha > 96, 255, 0)
    im = Image.fromarray(rgba, "RGBA")
    return im.resize((size, size), Image.NEAREST)


def main():
    for name in FRAMES:
        svg = svg_for(name)
        (PIA / f"{name}.svg").write_text(svg)
        print(name, "svg", len(svg) // 1024, "KB")
        for size in (192, 384, 512, 1024):
            png_for(name, size).save(PIA / f"{name}-{size}.png")
    # Base portrait for icon / OG: the idle frame, same artwork.
    (PIA / "pia-traced.svg").write_text(svg_for("idle"))
    for size in (192, 512, 1024):
        png_for("idle", size).save(PIA / f"pia-traced-{size}.png")
    print("done")


if __name__ == "__main__":
    main()
