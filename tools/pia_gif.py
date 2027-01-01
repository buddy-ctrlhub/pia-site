#!/usr/bin/env python3
"""Pia GIF-style animated WebP from her locked final frames.
Real sequential frames, geometric transform only, no pose blending
(no ghosting), no shape change. 12 fps, 3s loop, 384px."""
import math, os
from PIL import Image

BASE = os.path.join(os.path.dirname(__file__), "..", "assets", "pia")
SIZE = 288
FPS_MS = 100  # ~12fps like a hand-made GIF
N = 24

def load(name):
    im = Image.open(os.path.join(BASE, f"frame-{name}.webp")).convert("RGBA")
    return im.resize((SIZE, SIZE), Image.LANCZOS)

FRAMES = {n: load(n) for n in
          ["idle","blink","talk","waving","celebrating","sleeping","ringing","thinking"]}

def transform(im, dx, dy, rot, sx, sy):
    w, h = int(SIZE*sx), int(SIZE*sy)
    r = im.resize((w, h), Image.LANCZOS)
    if rot:
        r = r.rotate(rot, resample=Image.BICUBIC, expand=False)
    canvas = Image.new("RGBA", (SIZE, SIZE), (0,0,0,0))
    canvas.alpha_composite(r, ((SIZE-w)//2 + int(dx), (SIZE-h) + int(dy)))
    return canvas

def pose(state, i):
    t = i / N
    s = math.sin(t * math.pi * 2)
    if state == "idle":
        name = "blink" if i in (11,12) else "idle"
        return name, 0, -2*s, 0.6*s, 1+0.006*s, 1-0.006*s
    if state == "blink":
        name = "blink" if 4 <= i < 8 else "idle"
        return name, 0, -2*s, 0.5*s, 1, 1
    if state == "talk":
        name = "talk" if (i//3) % 2 == 0 else "idle"
        return name, 0, -2.5*abs(math.sin(t*math.pi*6)), 0.8*math.sin(t*math.pi*6), 1, 1
    if state == "waving":
        name = "waving" if (i//6) % 2 == 0 else "idle"
        return name, 0, -3*abs(s), 2.2*s, 1, 1
    if state == "celebrating":
        name = "celebrating" if (i//6) % 2 == 0 else "waving"
        hop = -10*abs(math.sin(t*math.pi*4))
        return name, 0, hop, 2.5*math.sin(t*math.pi*4), 1+0.01*s, 1-0.01*s
    if state == "sleeping":
        name = "sleeping"
        return name, 0, -1.5*s, 0.4*s, 1+0.012*s, 1-0.012*s
    if state == "ringing":
        name = "ringing" if (i//3) % 2 == 0 else "idle"
        return name, 2*math.sin(t*math.pi*12), -1, 1.5*math.sin(t*math.pi*12), 1, 1
    if state == "thinking":
        name = "thinking" if (i//9) % 2 == 0 else "idle"
        return name, 0, -2*s, 1.8*s, 1, 1
    raise ValueError(state)

for state in FRAMES:
    seq = []
    for i in range(N):
        name, dx, dy, rot, sx, sy = pose(state, i)
        seq.append(transform(FRAMES[name], dx, dy, rot, sx, sy))
    out = os.path.join(BASE, f"anim-{state}.webp")
    seq[0].save(out, save_all=True, append_images=seq[1:], duration=FPS_MS,
                loop=0, quality=68, method=4)
    print(state, os.path.getsize(out)//1024, "KB")
