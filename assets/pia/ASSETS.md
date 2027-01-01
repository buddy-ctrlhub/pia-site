# Pia assets — canonical map (skills pass 2026-12-30)

Locked shape, never change: cream pixel dove, pine-green headset + mic,
butter-yellow scarf, sleepy eyes, tuft. One Pia everywhere.

## Canonical (use these)

| Set | Files | Use |
|---|---|---|
| Original poses | `orig-{idle,blink,talk,waving,thinking,sleeping,celebrating,ringing}.png` (440px, feet aligned y=431), `orig-master.png` | Source of truth for shape |
| Light frames | `frame-*.webp` (12–16KB) | Site state frames, weak devices |
| Animated | `anim-*.webp` (216px, 15fps, 111–367KB, `make_anim.py`) | Capable devices; no crossfade ghost |
| In-between | `mid-*.webp` | 50% blends — only as 1-frame bridge, never held (ghost) |
| Pixel vector | `pixel-*.svg` (64 grid, crispEdges, 13–17KB) + `pixel-*-{192,384,512,1024}.png` (27 colours) | True pixel Pia, icons/favicon |
| Traced vector | `orig-*.svg` (viewBox 440), `idle.svg`/`pia-traced.svg` (128 grid) | Scalable original |
| Marketing video | `pia-hero.mp4` (720, 30fps), `pia-animated.mp4/.webm` (512) via `make_marketing.py` | Correct locked shape, no sparkles/ghost |
| Static sizes | `orig-{192,512}.png` | HTML `<img>` |

## Non-canonical (kept, do not ship as Pia)

- `pia.svg`, `pia-{idle,blink,talk,wave,think,sleep,ring,celebrate}.svg` +
  `pia-*.png`: flat round sparkle eyes, no sleepy look — different character.
- `clean-*.svg`, `clean-*.png`: stroked cartoon redraw — different character.
- `blink/celebrating/idle/ringing/sleeping/talk/thinking/waving .svg/.png/.webp`
  (128-grid traced set): usable silhouette, superseded by `orig-*`/`frame-*`.
- `sprite-sheet.webp`, `pia-animated.webp`: old sheets with sparkles/ghost frames.
- Duplicates (identical bytes): `pia.svg`=`pia-idle.svg`,
  `pia-{192,384,512,1024}.png`=`pia-idle-*`, `pia-blink-*`=`pia-sleep-*`,
  `idle.svg`=`pia-traced.svg`, `pixel-{192,512}.png`=`pixel-idle-*`.

## Rules

- No crossfade longer than ~160ms between poses: long fades = ghost double Pia.
- Pose swaps are instant cuts; body bob/sway/squash physics carries smoothness.
- Talk beak step ~290ms, wave ~460–510ms, ring sway ~2.2Hz, blink ~180ms
  every ~3.2s on calm states only (not inside talk/wave loops).
- `image-rendering: pixelated` only for integer upscale of the 64-grid pixel
  set; on the detailed 440px poses it aliases and shimmers while bobbing.
- Regenerate, don't hand-edit: `make_anim.py`, `make_marketing.py`.
