#!/usr/bin/env python3
"""Pia dove as clean vector SVG + transparent PNG exports. Drawn from scratch
with shapes/paths (no cropped photos). States: idle blink talk wave celebrate
sleep ring think. Run: python3 tools/pia_vector.py"""
import pathlib
from PIL import Image, ImageDraw

OUT = pathlib.Path.home() / "workspace/pia-site/assets/pia"
CREAM, CREAM_D, GREY, PINE, PINE_D, BUTTER, BUTTER_D = (
    "#fdf6e9", "#f3e3c8", "#c9c4bb", "#1f6b4a", "#14432e", "#f6c453", "#e0a83a")
PEACH, INK, BLUSH = "#f2a65a", "#2b2620", "#f6c9b8"

def svg(state):
    eyes = {
        "blink": '<path d="M150 205 q14 10 28 0 M242 205 q14 10 28 0" stroke="%s" stroke-width="7" fill="none" stroke-linecap="round"/>' % INK,
        "sleep": '<path d="M150 208 q14 10 28 0 M242 208 q14 10 28 0" stroke="%s" stroke-width="7" fill="none" stroke-linecap="round"/><text x="318" y="120" font-size="42" fill="%s" font-family="sans-serif" font-weight="700">z</text><text x="345" y="88" font-size="30" fill="%s" font-family="sans-serif" font-weight="700">z</text>' % (INK, PINE, PINE),
        "celebrate": '<path d="M150 212 q14-16 28 0 M242 212 q14-16 28 0" stroke="%s" stroke-width="7" fill="none" stroke-linecap="round"/>' % INK,
        "think": '<circle cx="170" cy="200" r="9" fill="%s"/><circle cx="262" cy="200" r="9" fill="%s"/><circle cx="330" cy="105" r="7" fill="%s"/><circle cx="355" cy="82" r="10" fill="%s"/><circle cx="385" cy="55" r="13" fill="%s"/>' % (INK, INK, GREY, GREY, GREY),
    }.get(state, '<circle cx="164" cy="202" r="10" fill="%s"/><circle cx="256" cy="202" r="10" fill="%s"/><circle cx="168" cy="198" r="3.5" fill="#fff"/><circle cx="260" cy="198" r="3.5" fill="#fff"/>' % (INK, INK))
    beak = ('<path d="M196 228 L224 228 L210 252 Z" fill="%s"/><path d="M198 230 L222 230 L210 242 Z" fill="#c97b3f"/>' % PEACH
            if state == "talk" else
            '<path d="M194 226 Q210 218 226 226 Q210 244 194 226 Z" fill="%s"/>' % PEACH)
    wing_l = ('<ellipse cx="88" cy="242" rx="34" ry="62" fill="%s" transform="rotate(18 88 242)"/>' % GREY
              if state == "celebrate" else
              '<ellipse cx="101" cy="327" rx="34" ry="56" fill="%s" transform="rotate(14 101 327)"/>' % GREY)
    wing_r = ('<ellipse cx="332" cy="242" rx="34" ry="62" fill="%s" transform="rotate(-18 332 242)"/>' % GREY
              if state in ("celebrate", "wave") else
              '<ellipse cx="319" cy="327" rx="34" ry="56" fill="%s" transform="rotate(-14 319 327)"/>' % GREY)
    ring = ('<path d="M352 130 q26 30 0 62 M378 112 q40 48 0 98" stroke="%s" stroke-width="9" fill="none" stroke-linecap="round"/>' % BUTTER_D
            if state == "ring" else "")
    tilt = {"think": -4, "sleep": 5, "ring": -3}.get(state, 0)
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 420 420" role="img" aria-label="Pia">
<g transform="rotate({tilt} 210 220)">
<ellipse cx="210" cy="392" rx="92" ry="14" fill="#000" opacity="0.10"/>
{wing_l}{wing_r}
<path d="M210 78 Q318 78 332 205 Q342 300 292 356 Q210 398 128 356 Q78 300 88 205 Q102 78 210 78 Z" fill="{CREAM}"/>
<path d="M128 356 Q210 398 292 356 Q268 392 210 392 Q152 392 128 356 Z" fill="{CREAM_D}"/>
<circle cx="140" cy="238" r="17" fill="{BLUSH}" opacity="0.75"/>
<circle cx="280" cy="238" r="17" fill="{BLUSH}" opacity="0.75"/>
{eyes}{beak}
<path d="M104 190 Q96 72 210 66 Q324 72 316 190" fill="none" stroke="{PINE}" stroke-width="17" stroke-linecap="round"/>
<rect x="78" y="178" width="46" height="78" rx="21" fill="{PINE}"/>
<rect x="296" y="178" width="46" height="78" rx="21" fill="{PINE}"/>
<rect x="90" y="194" width="22" height="46" rx="11" fill="{PINE_D}"/>
<path d="M112 252 Q150 292 196 282" fill="none" stroke="{PINE}" stroke-width="11" stroke-linecap="round"/>
<circle cx="202" cy="280" r="13" fill="{PINE_D}"/>
<path d="M118 322 Q210 352 302 322 L302 356 Q210 386 118 356 Z" fill="{BUTTER}"/>
<path d="M118 322 Q210 352 302 322" fill="none" stroke="{BUTTER_D}" stroke-width="7"/>
<path d="M258 344 L258 398 M272 342 L272 398 M286 340 L286 396" stroke="{BUTTER_D}" stroke-width="6" stroke-linecap="round"/>
<path d="M250 340 L296 336 L296 398 L250 398 Z" fill="{BUTTER}"/>
{ring}
</g></svg>'''

STATES = ["idle", "blink", "talk", "wave", "celebrate", "sleep", "ring", "think"]

def png(state, size):
    # Render the same vector shapes with PIL at supersample, transparent.
    S = size * 3; k = S / 420
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    def E(box, fill): d.ellipse([v * k for v in box], fill=fill)
    def P(pts, fill): d.polygon([(x * k, y * k) for x, y in pts], fill=fill)
    def L(pts, fill, w): d.line([(x * k, y * k) for x, y in pts], fill=fill, width=int(w * k), joint="curve")
    E([118, 378, 302, 406], (0, 0, 0, 26))
    if state == "celebrate":
        E([48,178,128,308], GREY); E([292,178,372,308], GREY)
    elif state == "wave":
        E([62,272,140,382], GREY); E([292,178,372,308], GREY)
    else:
        E([62,272,140,382], GREY); E([280,272,358,382], GREY)
    E([86, 66, 334, 398], CREAM)                      # body
    E([120, 330, 300, 400], CREAM_D)                  # belly shade
    E([123, 221, 157, 255], BLUSH); E([263, 221, 297, 255], BLUSH)
    if state in ("blink", "sleep"):
        L([(150, 205), (164, 212), (178, 205)], INK, 7); L([(242, 205), (256, 212), (270, 205)], INK, 7)
    elif state == "celebrate":
        L([(150, 212), (164, 198), (178, 212)], INK, 7); L([(242, 212), (256, 198), (270, 212)], INK, 7)
    else:
        E([154, 192, 174, 212], INK); E([246, 192, 266, 212], INK)
        E([161, 195, 168, 202], "#fff"); E([253, 195, 260, 202], "#fff")
    if state == "talk": P([(196, 228), (224, 228), (210, 252)], PEACH)
    else: P([(194, 226), (226, 226), (210, 244)], PEACH)
    d.arc([100 * k, 60 * k, 320 * k, 260 * k], 180, 360, fill=PINE, width=int(17 * k))
    d.rounded_rectangle([78 * k, 178 * k, 124 * k, 256 * k], radius=21 * k, fill=PINE)
    d.rounded_rectangle([296 * k, 178 * k, 342 * k, 256 * k], radius=21 * k, fill=PINE)
    d.rounded_rectangle([90 * k, 194 * k, 112 * k, 240 * k], radius=11 * k, fill=PINE_D)
    L([(112, 252), (150, 285), (196, 282)], PINE, 11); E([189, 267, 215, 293], PINE_D)
    P([(118, 322), (302, 322), (302, 356), (118, 356)], BUTTER)
    P([(250, 340), (296, 336), (296, 398), (250, 398)], BUTTER)
    L([(118, 322), (210, 348), (302, 322)], BUTTER_D, 7)
    if state == "ring":
        d.arc([330 * k, 120 * k, 390 * k, 210 * k], -60, 60, fill=BUTTER_D, width=int(9 * k))
        d.arc([355 * k, 100 * k, 425 * k, 230 * k], -60, 60, fill=BUTTER_D, width=int(9 * k))
    if state == "think":
        E([323, 98, 337, 112], GREY); E([345, 72, 365, 92], GREY); E([372, 42, 398, 68], GREY)
    return im.resize((size, size), Image.LANCZOS)

if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    for st in STATES:
        (OUT / f"pia-{st}.svg").write_text(svg(st))
        for size in (192, 384, 512, 1024):
            png(st, size).save(OUT / f"pia-{st}-{size}.png")
    (OUT / "pia.svg").write_text(svg("idle"))
    for size in (192, 384, 512, 1024):
        png("idle", size).save(OUT / f"pia-{size}.png")
    print("done", len(list(OUT.glob('pia*'))))
