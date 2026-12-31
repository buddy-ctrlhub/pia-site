# Pia site assets — contract for page builders

Two files do everything; no inline CSS/JS, no external requests:

```html
<link rel="stylesheet" href="/assets/style.css">
<script src="/assets/app.js" defer></script>
```

(Adjust the relative path per folder depth, e.g. `../assets/style.css`
from `/ar/…`. Fonts load relative to the CSS file, so they just work.)

## Page identity

Put the page slug on `<body>` — it picks that page's Arabic font
(headings stay Clash Display, body stays Satoshi; Arabic glyphs use the
page font). Slugs: `home`, `features`, `calls`, `plans`, `about`, `story`,
`game`, `faq`, `download`, `privacy`, `contact`, `root`
(aliases `telephony`, `pricing`, `help`, `app`, `legal`, `terms` also work).
Mapping table: `fonts/FONTS.md`.

Arabic pages: `<html lang="ar" dir="rtl">`. German/English: `dir="ltr"`.
The stylesheet uses logical properties throughout, so both directions
mirror correctly with no extra classes.

## Root page (`/`)

`<body data-page="root">` — `app.js` reads `localStorage["pia-lang"]`,
else the device language (`navigator.languages`), and redirects to
`/ar/`, `/de/` or `/en/` (default `de`). Add `data-no-redirect` on
`<body>` or `?stay=1` to show a manual picker instead
(style: `.lang-picker`).

## Language switcher

```html
<details class="lang-menu" data-lang-menu>
  <a href="../ar/" data-lang-choice="ar">العربية</a>
  <a href="../de/" data-lang-choice="de" aria-current="true">Deutsch</a>
  <a href="../en/" data-lang-choice="en">English</a>
</nav>
```

Clicking saves the choice to `localStorage["pia-lang"]`.

## Mobile menu

```html
<button class="nav-toggle" data-nav-toggle aria-controls="main-nav" aria-expanded="false">☰ Menu</button>
<ul class="nav-links" id="main-nav" data-nav>…</ul>
```

JS toggles `.open` + `aria-expanded`; closes on link click, Escape,
or outside click.

## Memory game (page `game`)

```html
<div class="game-shell">
  <div class="game-bar">
    <span class="moves" data-game-moves></span>
    <p class="game-status" data-game-status aria-live="polite"></p>
    <button class="btn btn-rose" data-game-reset type="button">…</button>
  </div>
  <div data-game data-game-pairs="8"></div>
</div>
```

JS deals shuffled card buttons (warm symbols, no stars), counts moves,
announces matches/win in the page language (ar/de/en), reset re-deals.
`data-game-pairs` optional (default 8, max 12).

## Building blocks in style.css

`.wrap`, `.section`, `.eyebrow`, `.lead`, `.hero` (+`.hero-card`),
`.btn` / `.btn-rose` / `.btn-ghost`, `.btn-row`, `.grid`, `.card`
(+`.glyph`), `.plan` (+`.featured`, `.price`), `details.faq`, `.quote`,
`.site-header` / `.brand` / `.nav-links`, `.site-footer`, form controls,
`.reveal` (fade-in on scroll, disabled under reduced-motion),
`[data-year]` (JS fills the current year).

Guarantees: every link/button/input/summary is at least 44px tall,
`:focus-visible` ring, `prefers-reduced-motion` respected, responsive
grids that never overflow the screen, cream/rose/deep-purple palette
(no pure white/black).
