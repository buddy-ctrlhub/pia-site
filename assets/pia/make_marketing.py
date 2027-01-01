#!/usr/bin/env python3
"""Regenerate pia-hero.mp4 + pia-animated.mp4/.webm with the locked Pia.

Skills pass 2026-12-30: the old pia-hero.mp4 showed a different flat Pia
(round sparkle eyes, envelope scarf, no tuft) and pia-animated had baked
crossfade ghost frames + sparkles. Now: original poses only, one at a time
(no crossfade = no ghost), continuous body physics through pose cuts,
cream background, Pia dominant in frame, no text, no sparkles.
Choreography (choreograph skill): idle lead-in -> wave -> talk ->
celebrate -> settle idle; one focal subject, everything else still.
Run: python3 make_marketing.py
"""
import math, os, subprocess
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
CREAM = (253, 246, 233)
POSES = {n: Image.open(os.path.join(HERE, f"orig-{n}.png")).convert("RGBA")
         for n in ["idle", "blink", "talk", "waving", "celebrating"]}

# (pose, seconds, bob_px@720, sway_deg, tempo_hz) ; talk alternates beak
TIMELINE = [
    ("idle", 1.6, 5, 1.2, 0.25),
    ("blink", 0.18, 5, 1.2, 0.25),
    ("waving", 2.0, 6, 2.5, 0.40),
    ("talk", 2.32, 5, 1.2, 0.43),
    ("celebrating", 1.68, 11, 2.0, 0.60),
    ("idle", 1.6, 5, 1.2, 0.25),
]
FPS = 30

def render(size):
    scale = size / 720
    resized = {n: im.resize((round(size * 0.82),) * 2, Image.LANCZOS)
               for n, im in POSES.items()}
    total = sum(s for _, s, *_ in TIMELINE)
    frames = []
    cache = {}
    # continuous phase across segments: amplitude/tempo blend, no jumps
    bob_amp, sway_amp, hz, phase = 5.0, 1.2, 0.25, 0.0
    t = 0.0
    for pose, secs, b, sw, h in TIMELINE:
        for i in range(round(secs * FPS)):
            k = 1 - math.exp(-(1 / FPS) * 2.1)  # settle ~0.9s like site physics
            bob_amp += (b - bob_amp) * k
            sway_amp += (sw - sway_amp) * k
            hz += (h - hz) * k
            phase += (1 / FPS) * hz * 2 * math.pi
            p = pose
            if pose == "talk":
                p = "talk" if int(t / 0.29) % 2 == 0 else "idle"
            if pose == "celebrating":
                p = "celebrating" if int(t / 0.42) % 2 == 0 else "waving"
            bob = round(math.sin(phase) * bob_amp * scale / 0.5) * 0.5
            sway = round(math.sin(phase * 0.5 + 0.6) * sway_amp / 0.1) * 0.1
            squash = 1 + round(math.sin(phase + math.pi / 2) * 0.012 / 0.002) * 0.002
            key = (p, bob, sway, squash)
            if key in cache:
                frames.append(cache[key]); t += 1 / FPS; continue
            img = resized[p]
            canvas = Image.new("RGBA", (size, size), CREAM + (255,))
            canvas.alpha_composite(img, ((size - img.width) // 2,
                                         round(size * 0.07)))
            ax, ay = size / 2, size * 0.92
            th = math.radians(sway)
            sx, sy = 2 - squash, squash
            c, s = math.cos(th), math.sin(th)
            a, bb, d, e = c / sx, s / sx, -s / sy, c / sy
            f = ax - a * ax - bb * ay
            g = ay - d * ax - e * ay - bob / sy
            cache[key] = canvas.transform((size, size), Image.AFFINE,
                                           (a, bb, f, d, e, g),
                                           resample=Image.BILINEAR, fillcolor=CREAM).convert("RGB")
            frames.append(cache[key])
            t += 1 / FPS
    return frames

def encode(frames, out, codec_args):
    size = frames[0].width
    proc = subprocess.Popen(
        ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
         "-s", f"{size}x{size}", "-r", str(FPS), "-i", "-", *codec_args, out],
        stdin=subprocess.PIPE)
    for fr in frames:
        proc.stdin.write(fr.tobytes())
    proc.stdin.close(); proc.wait()
    print(out, len(frames), "frames", os.path.getsize(out) // 1024, "KB")

hero = render(720)
encode(hero, os.path.join(HERE, "pia-hero.mp4"),
       ["-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18",
        "-movflags", "+faststart"])
small = render(512)
encode(small, os.path.join(HERE, "pia-animated.mp4"),
       ["-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "19",
        "-movflags", "+faststart"])
encode(small, os.path.join(HERE, "pia-animated.webm"),
       ["-c:v", "libvpx-vp9", "-b:v", "0", "-crf", "34", "-cpu-used", "4", "-row-mt", "1"])
