#!/usr/bin/env python3
"""Pia original-quality assets: no redraw, no downscale.

PNGs are the original transparent frames themselves, converted losslessly.
SVGs are a detailed colour trace (vtracer, polygon mode) of those same
frames, so the shape, colours and pixel-art detail stay the original's.
The 1600px master gets its white background flood-filled to transparent.
"""
from collections import deque
from pathlib import Path

import numpy as np
import vtracer
from PIL import Image
from scipy import ndimage

ROOT = Path(__file__).resolve().parent.parent
PIA = ROOT / "assets" / "pia"
MASTER = Path.home() / "workspace/imagine_media" / (
    "media-generation-pixel-art-avatar-pia-same-soft-0-"
    "c1e727ac-4327-4afc-bd6f-c7bc12808e0f.webp"
)
FRAMES = ["idle", "blink", "talk", "waving",
          "celebrating", "sleeping", "ringing", "thinking"]


def trace(png: Path, svg: Path) -> None:
    cfg = vtracer.Config(mode="polygon", filter_speckle=4,
                         color_precision=8, layer_difference=16,
                         path_precision=2)
    vtracer.convert_file(str(png), str(svg), cfg)


def master_transparent() -> None:
    im = Image.open(MASTER).convert("RGB")
    w, h = im.size
    px = im.load()
    seen = bytearray(w * h)
    q = deque()
    for x in range(w):
        q.append((x, 0)); q.append((x, h - 1))
    for y in range(h):
        q.append((0, y)); q.append((w - 1, y))
    while q:
        x, y = q.popleft()
        if not (0 <= x < w and 0 <= y < h) or seen[y * w + x]:
            continue
        r, g, b = px[x, y]
        if min(r, g, b) < 242:  # not background white: stop here
            continue
        seen[y * w + x] = 1
        q.extend(((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)))
    out = im.convert("RGBA")
    alpha = Image.frombytes("L", (w, h),
                            bytes(0 if s else 255 for s in seen))
    out.putalpha(alpha)
    out.save(PIA / "orig-master.png", optimize=True)


SPRITE_ORDER = ["idle", "blink", "talk", "waving",
                "thinking", "sleeping", "celebrating", "ringing"]
# Body centres measured on the sheet; spacing is irregular and the
# celebrating wings reach past the midpoint, so frames are assembled
# per connected component, not by a blind grid crop.
CENTRES = [170, 443, 716, 989, 1262, 1535, 1813, 2111]


def sprite_frames(sheet: Image.Image) -> dict:
    arr = np.array(sheet.convert("RGB")).astype(int)
    mask = arr.min(axis=2) < 242
    labels, count = ndimage.label(mask)
    sizes = ndimage.sum(mask, labels, range(1, count + 1))
    frames = {name: np.zeros((440, 440, 4), np.uint8)
              for name in SPRITE_ORDER}
    for lab in range(1, count + 1):
        ys, xs = np.where(labels == lab)
        if len(xs) < 12:
            continue
        cx = xs.mean()
        idx = int(np.argmin([abs(cx - c) for c in CENTRES]))
        if abs(cx - CENTRES[idx]) > 200 and sizes[lab - 1] < 3000:
            continue
        # Talk and waving touch on the sheet and form one component;
        # split that component at the midpoint between their centres.
        targets = [(idx, xs, ys)]
        if sizes[lab - 1] > 100000:
            mid = 846  # gap between talk wing and waving wing
            targets = [(2, xs[xs < mid], ys[xs < mid]),
                       (3, xs[xs >= mid], ys[xs >= mid])]
        for t_idx, txs, tys in targets:
            canvas = frames[SPRITE_ORDER[t_idx]]
            ox, oy = CENTRES[t_idx] - 220, 330
            dx, dy = txs - ox, tys - oy
            ok = (dx >= 0) & (dx < 440) & (dy >= 0) & (dy < 440)
            canvas[dy[ok], dx[ok], :3] = arr[tys[ok], txs[ok]]
            canvas[dy[ok], dx[ok], 3] = 255
    return {name: Image.fromarray(px, "RGBA")
            for name, px in frames.items()}


def main() -> None:
    sheet = Image.open(PIA / "sprite-sheet.webp").convert("RGB")
    extracted = sprite_frames(sheet)
    for frame in FRAMES:
        im = extracted[frame]
        png = PIA / f"orig-{frame}.png"
        im.save(png, optimize=True)  # exact original pixels, transparent
        trace(png, PIA / f"orig-{frame}.svg")
        print(frame, im.size, png.stat().st_size,
              (PIA / f"orig-{frame}.svg").stat().st_size)
    pia = Image.open(PIA / "pia.webp").convert("RGBA")
    pia.save(PIA / "orig-512.png", optimize=True)
    pia.resize((192, 192), Image.LANCZOS).save(
        PIA / "orig-192.png", optimize=True)
    master_transparent()
    print("master", (PIA / "orig-master.png").stat().st_size)


if __name__ == "__main__":
    main()
