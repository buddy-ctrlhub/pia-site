# Pia motion timings (measured in code)
- Crossfade: fade = clamp(frame interval x 0.82, 140ms, 420ms), ease-in-out, two layers.
- Talk: frame 170ms, fade 140ms, beak melts open/closed; body 0.9Hz bob 3.5px sway 1.8deg squash 0.02.
- Blink: natural, every 2.4-5.0s on calm states, close fade 130ms, hold 190ms, open fade 160ms.
- Idle: bob 3px, sway 1.2deg, 0.22Hz. Sleeping: 1.5px, 0.14Hz breath squash 0.02.
- Ringing: sway 4.5deg 2.2Hz. Dance: bob 8px sway 5deg 1.3Hz. Celebrating: bob 9px 1.1Hz.
- State change: physics blends with k = 1-exp(-dt*3.2), about 0.9s to settle, no jump.
- rAF continuous, dt clamped 50ms, hidden tab pauses, reduced-motion: no rAF, no fade.
- All 65 states: sequence crossfade + motion target (default bob 3px sway 1.6deg 0.4Hz).
