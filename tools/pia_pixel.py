#!/usr/bin/env python3
"""Pia as true pixel art: her agreed dove frames reduced to a 64x64
pixel grid, limited palette, hard square pixels. Output is SVG
rects with shape-rendering:crispEdges (transparent, no box) plus
transparent PNGs scaled with nearest-neighbour so pixels stay sharp.
Run: python3 tools/pia_pixel.py"""
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
PIA = ROOT / "assets" / "pia"
GRID = 64
STATES = ["idle", "blink", "talk", "waving", "celebrating",
          "sleeping", "ringing", "thinking"]


def pixel_grid(state):
    im = Image.open(PIA / f"{state}.webp").convert("RGBA")
    bbox = im.getchannel("A").getbbox()
    im = im.crop(bbox)
    # fit inside GRID with margin, keep aspect, centre
    scale = (GRID - 4) / max(im.size)
    w, h = round(im.size[0] * scale), round(im.size[1] * scale)
    small = im.resize((w, h), Image.BOX)
    # limited palette = real pixel art, not a photo in squares
    rgb = small.convert("RGB").quantize(colors=28, method=Image.MEDIANCUT).convert("RGB")
    alpha = small.getchannel("A")
    canvas = Image.new("RGBA", (GRID, GRID), (0, 0, 0, 0))
    ox, oy = (GRID - w) // 2, GRID - 2 - h
    px_rgb, px_a = rgb.load(), alpha.load()
    out = canvas.load()
    for y in range(h):
        for x in range(w):
            if px_a[x, y] > 110:
                out[ox + x, oy + y] = px_rgb[x, y] + (255,)
    return canvas


def svg(grid):
    px = grid.load()
    rects = []
    for y in range(GRID):
        x = 0
        while x < GRID:
            c = px[x, y]
            if c[3] == 0:
                x += 1
                continue
            x0 = x
            while x < GRID and px[x, y] == c:
                x += 1
            rects.append(
                f'<rect x="{x0}" y="{y}" width="{x - x0}" height="1" '
                f'fill="#{c[0]:02x}{c[1]:02x}{c[2]:02x}"/>')
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" '
            'shape-rendering="crispEdges">' + "".join(rects) + "</svg>")


for state in STATES:
    grid = pixel_grid(state)
    (PIA / f"pixel-{state}.svg").write_text(svg(grid))
    for size in (192, 384, 512, 1024):
        grid.resize((size, size), Image.NEAREST).save(PIA / f"pixel-{state}-{size}.png")
    print(state, (PIA / f"pixel-{state}.svg").stat().st_size)
# icon + og from idle pixel grid
idle = pixel_grid("idle")
idle.resize((192, 192), Image.NEAREST).save(PIA / "pixel-192.png")
idle.resize((512, 512), Image.NEAREST).save(PIA / "pixel-512.png")
print("icon/og done")
