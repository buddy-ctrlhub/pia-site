#!/usr/bin/env python3
"""Clean smooth vector Pia: same agreed dove, drawn with paths.
Cream round dove, pine headset + mic, butter scarf, crest tuft.
Transparent background, no rect, no box. States vary eyes/beak/wings."""
from pathlib import Path
PIA = Path(__file__).resolve().parent.parent / "assets" / "pia"
CREAM="#fdf3e3"; SHADE="#f3ddc0"; LINE="#c99b6d"; PINE="#1e5c46"; PINE2="#2e7d5f"
BUTTER="#f6c453"; BUTTER2="#e8a93d"; INK="#4a3421"; BLUSH="#f2c9a4"

def eyes(state):
    if state in ("blink","sleeping"):
        return (f'<path d="M118 158q14 8 28 0M238 158q14 8 28 0" fill="none" stroke="{INK}" stroke-width="7" stroke-linecap="round"/>')
    if state=="celebrating":
        return (f'<path d="M118 162q14-14 28 0M238 162q14-14 28 0" fill="none" stroke="{INK}" stroke-width="7" stroke-linecap="round"/>')
    if state=="thinking":
        return (f'<circle cx="140" cy="152" r="7" fill="{INK}"/><circle cx="260" cy="152" r="7" fill="{INK}"/>'
                f'<path d="M116 138q16-8 32-2M236 136q16-6 32 2" fill="none" stroke="{INK}" stroke-width="6" stroke-linecap="round"/>')
    return (f'<path d="M118 152q14 10 28 2M238 154q14 8 28-2" fill="none" stroke="{INK}" stroke-width="7" stroke-linecap="round"/>')

def beak(state):
    if state=="talk":
        return f'<ellipse cx="192" cy="178" rx="13" ry="11" fill="#e8a93d" stroke="{LINE}" stroke-width="3"/>'
    if state=="celebrating":
        return f'<path d="M178 170q14 16 28 0q-14 6-28 0z" fill="#e8a93d" stroke="{LINE}" stroke-width="3"/>'
    return f'<path d="M180 168q12-7 24 0q-6 12-12 12q-6 0-12-12z" fill="#f0b84e" stroke="{LINE}" stroke-width="3"/>'

def wings(state):
    left=f'<path d="M96 262q-34 44-22 92q4 16 24 14q30-4 38-44q6-34-8-58q-14-20-32-4z" fill="{CREAM}" stroke="{LINE}" stroke-width="4"/>'
    tips=f'<path d="M76 330q10 22 30 26M92 344q8 14 24 16" fill="none" stroke="#9db8a8" stroke-width="7" stroke-linecap="round"/>'
    if state=="waving":
        right=f'<path d="M292 250q44-30 52-78q3-18-14-20q-34 0-52 40q-14 32-6 52q6 14 20 6z" fill="{CREAM}" stroke="{LINE}" stroke-width="4"/>'
    elif state=="celebrating":
        left=f'<path d="M96 250q-44-30-52-78q-3-18 14-20q34 0 52 40q14 32 6 52q-6 14-20 6z" fill="{CREAM}" stroke="{LINE}" stroke-width="4"/>'
        right=f'<path d="M292 250q44-30 52-78q3-18-14-20q-34 0-52 40q-14 32-6 52q6 14 20 6z" fill="{CREAM}" stroke="{LINE}" stroke-width="4"/>'
        tips=""
    else:
        right=f'<path d="M292 262q34 44 22 92q-4 16-24 14q-30-4-38-44q-6-34 8-58q14-20 32-4z" fill="{CREAM}" stroke="{LINE}" stroke-width="4"/>'
    return left+right+tips

def svg(state):
    extra=""
    if state=="sleeping": extra=f'<text x="318" y="96" font-size="42" font-weight="700" fill="{PINE}">Zz</text>'
    if state=="ringing": extra=f'<path d="M52 120q-18 36 0 72M336 120q18 36 0 72" fill="none" stroke="{BUTTER2}" stroke-width="8" stroke-linecap="round"/>'
    if state=="thinking": extra=f'<circle cx="326" cy="84" r="10" fill="{BUTTER}"/><circle cx="348" cy="58" r="16" fill="{BUTTER}"/>'
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 384 384" role="img" aria-label="Pia">
<ellipse cx="192" cy="368" rx="96" ry="10" fill="#000" opacity="0.08"/>
<path d="M214 34q34-26 44-6q8 18-22 44q-20 16-36 8q-12-8-2-26q6-12 16-20z" fill="{CREAM}" stroke="{LINE}" stroke-width="4"/>
<path d="M192 52q104 0 118 96q10 66-22 104q34 30 30 74q-6 52-126 52t-126-52q-4-44 30-74q-32-38-22-104q14-96 118-96z" fill="{CREAM}" stroke="{LINE}" stroke-width="4"/>
<ellipse cx="192" cy="318" rx="86" ry="48" fill="#fff8ec"/>
{wings(state)}
<ellipse cx="142" cy="368" rx="34" ry="13" fill="{SHADE}" stroke="{LINE}" stroke-width="3"/>
<ellipse cx="246" cy="368" rx="34" ry="13" fill="{SHADE}" stroke="{LINE}" stroke-width="3"/>
<ellipse cx="108" cy="182" rx="20" ry="12" fill="{BLUSH}" opacity="0.75"/>
<ellipse cx="276" cy="182" rx="20" ry="12" fill="{BLUSH}" opacity="0.75"/>
{eyes(state)}{beak(state)}
<path d="M82 148q-6-86 110-96q112 8 110 96" fill="none" stroke="{PINE}" stroke-width="15" stroke-linecap="round"/>
<rect x="52" y="126" width="52" height="82" rx="26" fill="{PINE}"/>
<rect x="64" y="140" width="28" height="54" rx="14" fill="{PINE2}"/>
<rect x="282" y="126" width="44" height="76" rx="22" fill="{PINE}"/>
<path d="M92 204q34 34 84 30" fill="none" stroke="{PINE}" stroke-width="11" stroke-linecap="round"/>
<ellipse cx="188" cy="234" rx="20" ry="15" fill="{PINE}"/>
<path d="M78 232q114 28 228 0l-4 40q-110 24-220 0z" fill="{BUTTER}" stroke="{BUTTER2}" stroke-width="4"/>
<path d="M88 250q104 20 208 0" fill="none" stroke="{BUTTER2}" stroke-width="5" stroke-linecap="round"/>
<path d="M242 264h48l-3 84q-21 8-42 0z" fill="{BUTTER}" stroke="{BUTTER2}" stroke-width="4"/>
<path d="M252 334v12M266 336v12M280 334v12" stroke="{BUTTER2}" stroke-width="5" stroke-linecap="round"/>
{extra}</svg>'''

STATES=["idle","blink","talk","waving","celebrating","sleeping","ringing","thinking"]
if __name__=="__main__":
    for s in STATES:
        (PIA/f"clean-{s}.svg").write_text(svg(s)); print(s, len(svg(s)))
