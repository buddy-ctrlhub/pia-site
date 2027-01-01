#!/usr/bin/env python3
"""Regenerate anim-*.webp: Pia locked shape, smooth natural motion, no ghosting.

How: one original pose at a time (orig-*.png, never blended/crossfaded, so no
double-exposure ghost frames), body carried by continuous transform physics
(bob + sway lag + breath squash, sine, integer cycles = seamless loop).
Pose swaps are instant cuts at natural rhythm (talk ~290ms, ring ~340ms,
celebrate ~420ms, blink ~180ms every ~3.2s) while the body transform keeps
moving through the cut, so nothing jumps. 15fps, 216px.
Run: python3 make_anim.py   (writes anim-<state>.webp next to this file)
"""
import math, os
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
SIZE, FPS = 216, 15  # display is 168-190px; light beats retina (washing-machine rule)
POSES = {n: Image.open(os.path.join(HERE, f"orig-{n}.png")).convert("RGBA")
         for n in ["idle", "blink", "talk", "waving", "thinking",
                   "sleeping", "celebrating", "ringing"]}

# state: (seconds, bob_px, sway_deg, tempo_hz, squash, pose_at(t)->name)
def every(step, a, b):
    return lambda t: a if int(t / step) % 2 == 0 else b

STATES = {
    "idle":        (3.2, 3.0, 1.2, 0.25, 0.008,
                    lambda t: "blink" if 2.90 <= t < 3.08 else "idle"),
    "blink":       (3.2, 2.0, 0.8, 0.25, 0.010,
                    lambda t: "idle" if 2.90 <= t < 3.20 else "blink"),
    "talk":        (2.32, 2.5, 1.2, 0.43, 0.012, every(0.29, "talk", "idle")),
    "waving":      (2.5, 3.0, 2.5, 0.40, 0.010, lambda t: "waving"),
    "thinking":    (3.2, 2.0, 2.6, 0.25, 0.008, lambda t: "thinking"),
    "sleeping":    (3.6, 1.5, 0.6, 0.14, 0.020, lambda t: "sleeping"),
    "celebrating": (2.52, 5.5, 2.0, 0.60, 0.025, lambda t: "celebrating"),  # held pose + jump bob; pose swap spiked diff 36.9
    "ringing":     (2.04, 1.2, 2.5, 1.10, 0.008, lambda t: "ringing"),  # held pose + 2.2Hz sway; arc flicker removed
}

def frame(pose, bob, sway_deg, squash):
    """Pose on SIZE canvas, transformed around the feet anchor (50%, 92%)."""
    base = pose.resize((198, 198), Image.LANCZOS)
    canvas = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
    canvas.alpha_composite(base, ((SIZE - 198) // 2, 6))
    ax, ay = SIZE / 2, SIZE * 0.92
    th = math.radians(sway_deg)
    sx, sy = 2 - squash, squash  # volume-preserving-ish squash
    # inverse affine: p_src = R(-th) * S(1/sx, 1/sy) * (p_dst - anchor) + anchor - bob
    c, s = math.cos(th), math.sin(th)
    a = c / sx; b = s / sx
    d = -s / sy; e = c / sy
    f = ax - a * ax - b * ay
    g = ay - d * ax - e * ay - bob / sy
    return canvas.transform((SIZE, SIZE), Image.AFFINE, (a, b, f, d, e, g),
                            resample=Image.BICUBIC)

for name, (secs, bob_px, sway_deg, hz, squash_amp, pose_at) in STATES.items():
    n = round(secs * FPS)
    frames = []
    for i in range(n):
        t = i / FPS
        phase = 2 * math.pi * hz * t
        # quantize transform: slow sine steps repeat frames, which the
        # encoder stores once with a longer duration (light + pixel-step feel)
        q = 1.0 if hz > 0.5 else 0.6
        bob = round(math.sin(phase) * bob_px / q) * q
        sway = round(math.sin(phase * 0.5 + 0.6) * sway_deg / (q * 0.4)) * (q * 0.4)
        squash = 1 + round(math.sin(phase + math.pi / 2) * squash_amp / 0.004) * 0.004
        frames.append(frame(POSES[pose_at(t)], bob, sway, squash))
    # merge consecutive identical frames into one longer-duration frame
    uniq, durs = [frames[0]], [1000 // FPS]
    for fr in frames[1:]:
        if fr.tobytes() == uniq[-1].tobytes():
            durs[-1] += 1000 // FPS
        else:
            uniq.append(fr); durs.append(1000 // FPS)
    out = os.path.join(HERE, f"anim-{name}.webp")
    uniq[0].save(out, save_all=True, append_images=uniq[1:],
                 duration=durs, loop=0, quality=74, method=4)
    print(name, n, "->", len(uniq), "unique frames", round(secs, 2), "s",
          os.path.getsize(out) // 1024, "KB")
