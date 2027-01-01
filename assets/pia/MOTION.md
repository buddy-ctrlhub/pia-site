# Pia motion timings (measured in code)
- Crossfade: fade = clamp(frame interval x 0.82, 140ms, 420ms), ease-in-out, two layers.
- Talk: frame 170ms, fade 140ms, beak melts open/closed; body 0.9Hz bob 3.5px sway 1.8deg squash 0.02.
- Blink: natural, every 2.4-5.0s on calm states, close fade 130ms, hold 190ms, open fade 160ms.
- Idle: bob 3px, sway 1.2deg, 0.22Hz. Sleeping: 1.5px, 0.14Hz breath squash 0.02.
- Ringing: sway 4.5deg 2.2Hz. Dance: bob 8px sway 5deg 1.3Hz. Celebrating: bob 9px 1.1Hz.
- State change: physics blends with k = 1-exp(-dt*3.2), about 0.9s to settle, no jump.
- rAF continuous, dt clamped 50ms, hidden tab pauses, reduced-motion: no rAF, no fade.
- All 65 states: sequence crossfade + motion target (default bob 3px sway 1.6deg 0.4Hz).
- 2026-12-30 more frames, washing-machine rule: tier 2 (capable) inserts generated 50% in-between WebP frames between every pose, doubling frame rate at same cycle length (talk 170ms→85ms steps, ~11.8fps poses + 60fps rAF smoothstep crossfade + physics). Tier 1 (deviceMemory<=2GB, cores<=2, or save-data): original poses, 30fps physics. Tier 0 (reduced-motion or FPS watchdog avg>40ms): still/slow. FPS watchdog steps tier down automatically after 90 frames if avg frame >26ms. Frames 12-16KB WebP on demand per state (was 85-104KB SVG, 3 preloaded ~260KB; now 2 preloaded ~25KB). Secondary sway lag added.

## الإيقاع الطبيعي الموحد (2026-12-30)
نفس الحركات بالضبط، سموث بلا تقطيع ولا تسريع، بكل مكان: موقع وتطبيق و3D وفيديو.
- كلام: خطوة 289ms، ذوبان حتى 700ms، فيزياء 0.45Hz.
- تلويح: خطوة 510ms، فيزياء 0.4Hz.
- رمش: كل 3.2-6 ثوانٍ، إغلاق 240ms.
- هادئة: خطوة 1400ms، بلا حركات زائدة.
- انتقالات smootherstep، جسم bob/sway/breathing يمتزج بلا قفز.
- خفيف على غسالة: مستويات قدرة ومراقب FPS وتحميل عند الحاجة.
- إصلاح ghosting (2026-12-30): الذوبان صار قصيراً وحاداً 80-160ms (32% من الخطوة كحد أقصى)، رمش 70/90ms، حتى لا تظهر وضعيتان شبحيتان كأنه motion blur. نفس الحركات والإيقاع الطبيعي وفيزياء الجسم، خفيف على غسالة.

Balance (2026-12-30): fade = 52% of step, 140-270ms. Long fades ghost, short fades chop; continuous body physics carries smoothness. Blink 120/150ms.

## Skills pass 2026-12-30 (measured, fixed in assets)
- anim-*.webp regenerated (make_anim.py): 216px/15fps, one original pose at
  a time, NO crossfade (zero ghost frames), continuous bob/sway-lag/squash
  through instant pose cuts. Talk 290ms, celebrate 420ms, ring 340ms +
  2.2Hz sway, blink 180ms at ~2.9s. Sizes 111-367KB (was 232-332KB at
  288px/10fps with wing-teleport cuts, diff spike 26.7).
- pia-hero.mp4 was a different flat Pia (round eyes, envelope scarf):
  regenerated from original poses, 720px/30fps, idle->wave->talk->
  celebrate->idle, cream bg, no sparkles, no ghost. pia-animated.mp4
  672->412KB, .webm 1.8MB->203KB.
- KNOWN BUG outside assets (app.js, not edited here): tier-1 crossfade is
  fade=min(460, interval*0.88) — 88% of the step, ghosting almost the whole
  step, contradicting the 32%/80-160ms rule above. Fix: clamp(interval*0.32,
  80, 160). Also talking/waving sequences include blink every cycle
  (blink every ~680ms while talking) and ringing flips poses every 190ms.
