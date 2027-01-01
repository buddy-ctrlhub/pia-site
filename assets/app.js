/* Pia: site behaviour. External file only, no inline scripts,
   no external requests. Language choice is kept in localStorage
   under the key "pia-lang". */
(function () {
  "use strict";

  var SUPPORTED = ["de","en","tr","ar","hi","cs","uk","ru"];
  var DEFAULT_LANG = "de";
  var STORAGE_KEY = "pia-lang";

  document.documentElement.classList.add("js");

  function storedLang() {
    try {
      var value = window.localStorage.getItem(STORAGE_KEY);
      return SUPPORTED.indexOf(value) !== -1 ? value : null;
    } catch (err) {
      return null;
    }
  }

  function saveLang(lang) {
    if (SUPPORTED.indexOf(lang) === -1) return;
    try {
      window.localStorage.setItem(STORAGE_KEY, lang);
    } catch (err) {
      /* private mode etc.: choice simply is not remembered */
    }
  }

  function deviceLang() {
    var candidates = [];
    if (navigator.languages && navigator.languages.length) {
      candidates = candidates.concat(navigator.languages);
    }
    if (navigator.language) candidates.push(navigator.language);
    for (var i = 0; i < candidates.length; i++) {
      var code = String(candidates[i]).toLowerCase().split("-")[0];
      if (SUPPORTED.indexOf(code) !== -1) return code;
    }
    return DEFAULT_LANG;
  }

  /* ---- Root page: send the visitor to their language folder ---- */
  function maybeRedirectFromRoot() {
    if (!document.body || document.body.getAttribute("data-page") !== "root") return;
    if (/[?&]stay=1(?:&|$)/.test(window.location.search)) return;
    var dir = window.location.pathname.replace(/index\.html$/, "");
    if (!dir.endsWith("/")) dir += "/";
    window.location.replace(dir + (storedLang() || deviceLang()) + "/");
  }

  /* ---- Remember an explicit language choice ---- */
  function bindLangMenu() {
    document.querySelectorAll("[data-lang-menu]").forEach(function (menu) {
      var summary = menu.querySelector("summary");
      document.addEventListener("keydown", function (event) {
        if (event.key === "Escape" && menu.open) { menu.open = false; summary.focus(); }
      });
      document.addEventListener("click", function (event) {
        if (menu.open && !menu.contains(event.target)) menu.open = false;
      });
    });
  }

  function bindLanguageChoice() {
    var nodes = document.querySelectorAll("[data-lang-choice], .lang-menu a[data-lang]");
    nodes.forEach(function (node) {
      node.addEventListener("click", function () {
        saveLang(node.getAttribute("data-lang-choice") || node.getAttribute("data-lang"));
      });
    });
  }

  /* ---- Mobile menu ---- */
  function bindNav() {
    var toggle = document.querySelector("[data-nav-toggle]");
    if (!toggle) return;
    var targetId = toggle.getAttribute("aria-controls");
    var menu =
      (targetId && document.getElementById(targetId)) ||
      document.querySelector("[data-nav]") ||
      document.querySelector(".nav-links");
    if (!menu) return;

    function setOpen(open) {
      menu.classList.toggle("open", open);
      toggle.setAttribute("aria-expanded", open ? "true" : "false");
    }
    toggle.setAttribute("aria-expanded", "false");
    toggle.addEventListener("click", function () {
      setOpen(!menu.classList.contains("open"));
    });
    menu.addEventListener("click", function (event) {
      if (event.target.closest("a")) setOpen(false);
    });
    document.addEventListener("keydown", function (event) {
      if (event.key === "Escape" && menu.classList.contains("open")) {
        setOpen(false);
        toggle.focus();
      }
    });
    document.addEventListener("click", function (event) {
      if (
        menu.classList.contains("open") &&
        !menu.contains(event.target) &&
        !toggle.contains(event.target)
      ) {
        setOpen(false);
      }
    });
    var wide = window.matchMedia("(min-width: 56.01rem)");
    var onWide = function (event) { if (event.matches) setOpen(false); };
    if (wide.addEventListener) wide.addEventListener("change", onWide);
  }

  /* ---- Memory card game (page: game) ----
     Markup contract:
       <div data-game data-game-pairs="8"></div>
       <span data-game-moves>0</span>          (optional)
       <p data-game-status aria-live="polite"></p> (optional)
       <button data-game-reset>…</button>      (optional) */
  var STRINGS = {
    ar: {
      card: "بطاقة مخفية",
      moves: "الحركات",
      win: "أحسنت! وجدت كل الأزواج.",
      found: "زوج صحيح، أكمل!"
    },
    de: {
      card: "Verdeckte Karte",
      moves: "Züge",
      win: "Geschafft! Alle Paare gefunden.",
      found: "Ein Paar! Weiter so."
    },
    en: {
      card: "Hidden card",
      moves: "Moves",
      win: "Well done! Every pair found.",
      found: "A pair! Keep going."
    },
    tr: { card: "Kapalı kart", moves: "Hamle", win: "Oldu! Bütün çiftleri buldun.", found: "Bir çift! Devam et." },
    hi: { card: "छिपा कार्ड", moves: "चालें", win: "हो गया! सारे जोड़े मिल गए।", found: "एक जोड़ा! आगे बढ़ो।" },
    cs: { card: "Skrytá karta", moves: "Tahy", win: "Hotovo! Všechny páry nalezeny.", found: "Pár! Pokračuj." },
    uk: { card: "Прихована картка", moves: "Ходи", win: "Готово! Усі пари знайдено.", found: "Пара! Продовжуй." },
    ru: { card: "Скрытая карточка", moves: "Ходы", win: "Готово! Все пары найдены.", found: "Пара! Продолжай." }
  };

  function initGame(board) {
    var lang = (document.documentElement.lang || "de").toLowerCase().split("-")[0];
    var text = STRINGS[lang] || STRINGS.de;
    /* Arabic letters in the page typeface, the same face the page is set in.
       No dingbats, no stars. */
    var symbols = ["ب", "ت", "ث", "ج", "ح", "خ", "د", "ر", "س", "ش", "ع", "ق"];
    var pairCount = parseInt(board.getAttribute("data-game-pairs"), 10);
    if (!pairCount || pairCount < 2) pairCount = 8;
    pairCount = Math.min(pairCount, symbols.length);

    var movesEl = document.querySelector("[data-game-moves]");
    var statusEl = document.querySelector("[data-game-status]");
    var resetEl = document.querySelector("[data-game-reset]");

    var open = [];
    var matched = 0;
    var moves = 0;
    var locked = false;
    var generation = 0;

    function shuffle(list) {
      for (var i = list.length - 1; i > 0; i--) {
        var j = Math.floor(Math.random() * (i + 1));
        var tmp = list[i];
        list[i] = list[j];
        list[j] = tmp;
      }
      return list;
    }

    function render() {
      if (movesEl) movesEl.textContent = text.moves + ": " + moves;
    }

    function deal() {
      generation += 1;
      open = [];
      matched = 0;
      moves = 0;
      locked = false;
      board.innerHTML = "";
      board.classList.add("game-board");
      if (statusEl) statusEl.textContent = "";
      var deck = shuffle(symbols.slice(0, pairCount).concat(symbols.slice(0, pairCount)));
      deck.forEach(function (symbol) {
        var card = document.createElement("button");
        card.type = "button";
        card.className = "memory-card";
        card.dataset.symbol = symbol;
        card.setAttribute("aria-label", text.card);
        card.setAttribute("aria-pressed", "false");
        var face = document.createElement("span");
        face.className = "card-face";
        face.setAttribute("aria-hidden", "true");
        face.textContent = symbol;
        card.appendChild(face);
        card.addEventListener("click", function () {
          flip(card);
        });
        board.appendChild(card);
      });
      render();
    }

    function flip(card) {
      if (locked) return;
      if (card.classList.contains("flipped") || card.classList.contains("matched")) return;
      card.classList.add("flipped");
      card.setAttribute("aria-pressed", "true");
      card.setAttribute("aria-label", card.dataset.symbol);
      open.push(card);
      if (open.length < 2) return;

      moves += 1;
      render();
      var first = open[0];
      var second = open[1];
      open = [];

      if (first.dataset.symbol === second.dataset.symbol) {
        first.classList.add("matched");
        second.classList.add("matched");
        first.setAttribute("aria-disabled", "true");
        second.setAttribute("aria-disabled", "true");
        matched += 1;
        if (statusEl) {
          statusEl.textContent = matched === pairCount ? text.win : text.found;
        }
      } else {
        locked = true;
        var dealt = generation;
        window.setTimeout(function () {
          if (dealt !== generation) return;
          [first, second].forEach(function (cardEl) {
            cardEl.classList.remove("flipped");
            cardEl.setAttribute("aria-pressed", "false");
            cardEl.setAttribute("aria-label", text.card);
          });
          locked = false;
        }, 900);
      }
    }

    if (resetEl) resetEl.addEventListener("click", deal);
    deal();
  }

  /* ---- The call timer: one call across all pages ----
     The start time lives in sessionStorage, so walking from chapter
     to chapter keeps the same call running. Nothing leaves the tab. */
  function initCall() {
    var timer = document.querySelector("[data-call-timer]");
    if (timer) {
      var start = null;
      try {
        start = parseInt(window.sessionStorage.getItem("pia-call-start"), 10);
        if (!start || isNaN(start)) {
          start = Date.now();
          window.sessionStorage.setItem("pia-call-start", String(start));
        }
      } catch (err) {
        start = Date.now();
      }
      var tick = function () {
        var s = Math.max(0, Math.floor((Date.now() - start) / 1000));
        var h = Math.floor(s / 3600);
        var m = Math.floor((s % 3600) / 60);
        var rest = s % 60;
        var pad = function (n) { return (n < 10 ? "0" : "") + n; };
        timer.textContent = (h ? h + ":" + pad(m) : pad(m)) + ":" + pad(rest);
      };
      tick();
      window.setInterval(tick, 1000);
    }
    var stage = document.querySelector(".call-stage");
    var statusText = document.querySelector("[data-call-status-text]");
    var liveStatus = statusText ? statusText.textContent : "";
    document.querySelectorAll("[data-call-toggle]").forEach(function (btn) {
      var kind = btn.getAttribute("data-call-toggle");
      var key = "pia-call-" + kind;
      var apply = function (on) {
        btn.setAttribute("aria-pressed", on ? "true" : "false");
        if (stage) stage.classList.toggle(kind === "mute" ? "is-muted" : "is-speaker", on);
        if (kind === "mute" && statusText) {
          statusText.textContent = on ? btn.getAttribute("aria-label") : liveStatus;
        }
      };
      try { apply(window.sessionStorage.getItem(key) === "1"); } catch (err) { apply(false); }
      btn.addEventListener("click", function () {
        var on = btn.getAttribute("aria-pressed") !== "true";
        apply(on);
        try { window.sessionStorage.setItem(key, on ? "1" : "0"); } catch (err) {}
      });
    });
  }


  /* ---- Pia herself: pixel dove, one state per real event ----
     Frames: idle blink talk waving thinking sleeping celebrating ringing.
     The other states reuse a frame with their own motion and badge,
     so every situation has a face without inventing new artwork. */
  var PIA_FRAME = {
    idle: "idle", waking: "blink", connecting: "ringing", working: "thinking",
    making: "celebrating", waiting: "thinking", milestone: "celebrating",
    ringing: "ringing", talking: "talk", listening: "idle", thinking: "thinking",
    typing: "talk", searching: "thinking", calling: "ringing", "on-hold": "sleeping",
    success: "celebrating", error: "ringing", sleepy: "blink", sleeping: "sleeping",
    morning: "waving", reminder: "waving", approval: "thinking", dance: "celebrating",
    waving: "waving", blink: "blink", celebrating: "celebrating",
    hungry: "blink", coffee: "idle", "weather-rain": "blink", "weather-sun": "celebrating", travel: "waving", shopping: "thinking", money: "thinking", calendar: "waving", email: "talk", message: "talk", photo: "celebrating", music: "celebrating", workout: "celebrating", sick: "sleeping", birthday: "celebrating", gift: "waving", sorry: "blink", proud: "celebrating", shy: "blink", surprised: "ringing", confused: "thinking", idea: "celebrating", reading: "thinking", writing: "talk", cooking: "talk", driving: "idle", "waiting-call": "ringing", voicemail: "talk", transfer: "waving", mute: "sleeping", speaker: "talk", "low-battery": "blink", charging: "idle", update: "thinking", sync: "thinking", offline: "ringing", online: "celebrating", night: "sleeping", sunrise: "waving"
  };
  function initPia() {
    var el = document.querySelector("[data-pia]");
    if (!el) return;
    var img = el.querySelector("img");
    var reduced = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    /* Adaptive quality, washing-machine rule: 8 original poses
       only, no in-between frames. Weak hardware, data saver or
       reduced motion get a light or still Pia. Frames are
       12-16KB WebP, loaded on demand only. */
    var conn = navigator.connection || {};
    var weak = !!conn.saveData ||
      (navigator.deviceMemory && navigator.deviceMemory <= 2) ||
      (navigator.hardwareConcurrency && navigator.hardwareConcurrency <= 2);
    var tier = reduced ? 0 : (weak ? 1 : 2);
    function frameUrl(name) {
      return "/assets/pia/frame-" + name + ".webp?v=16";
    }
    var loaded = {};
    function preload(name) {
      if (!name || loaded[name]) return;
      loaded[name] = true;
      var pre = new Image(); pre.src = frameUrl(name);
    }
    preload("idle"); preload("waving");
    var holdUntil = 0, baseTimer = null, idleTimer = null, sleepTimer = null, clicks = 0;
    /* Real frame animation: each state flips between sprite frames at
       its own pace, so the eye sees her move, not a still picture. */
    var PIA_SEQ = {
      talking: [["talk", "idle"], 290],
      typing: [["talk", "idle"], 150],
      calling: [["talk", "idle", "ringing", "idle"], 220],
      ringing: [["ringing", "idle"], 340],
      connecting: [["ringing", "idle", "blink"], 240],
      error: [["ringing", "idle"], 160],
      waving: [["waving", "idle"], 510],
      morning: [["waving", "idle"], 510],
      reminder: [["waving", "idle"], 280],
      waking: [["blink", "idle", "waving"], 300],
      thinking: [["thinking", "idle", "thinking", "blink"], 520],
      searching: [["thinking", "idle"], 460],
      working: [["thinking", "talk", "thinking", "idle"], 380],
      waiting: [["thinking", "blink", "idle"], 560],
      approval: [["thinking", "idle", "blink"], 500],
      making: [["celebrating", "waving", "talk"], 300],
      celebrating: [["celebrating", "waving"], 280],
      milestone: [["celebrating", "waving", "celebrating", "blink"], 260],
      success: [["celebrating", "idle"], 320],
      dance: [["celebrating", "waving", "talk", "waving"], 230],
      sleeping: [["sleeping", "blink"], 950],
      "on-hold": [["sleeping", "idle"], 800],
      sleepy: [["blink", "idle", "blink", "sleeping"], 650],
      listening: [["idle", "idle", "blink", "idle"], 700],
      idle: [["idle", "idle", "blink", "idle"], 824],
      blink: [["blink", "idle"], 220],
      hungry: [["blink", "idle", "talk"], 620],
      coffee: [["idle", "blink", "talk"], 700],
      "weather-rain": [["blink", "idle"], 760],
      "weather-sun": [["celebrating", "waving"], 420],
      travel: [["waving", "idle", "talk"], 340],
      shopping: [["thinking", "idle", "talk"], 480],
      money: [["thinking", "blink"], 540],
      calendar: [["waving", "idle"], 380],
      email: [["talk", "idle"], 300],
      message: [["talk", "idle"], 240],
      photo: [["celebrating", "idle", "blink"], 460],
      music: [["celebrating", "waving", "talk"], 300],
      workout: [["celebrating", "waving"], 260],
      sick: [["sleeping", "blink"], 900],
      birthday: [["celebrating", "waving", "talk"], 280],
      gift: [["waving", "celebrating"], 400],
      sorry: [["blink", "idle"], 800],
      proud: [["celebrating", "idle"], 440],
      shy: [["blink", "idle", "blink"], 720],
      surprised: [["ringing", "blink", "idle"], 240],
      confused: [["thinking", "blink", "idle"], 520],
      idea: [["celebrating", "thinking", "talk"], 360],
      reading: [["thinking", "blink"], 680],
      writing: [["talk", "thinking"], 320],
      cooking: [["talk", "idle", "waving"], 460],
      driving: [["idle", "blink"], 600],
      "waiting-call": [["ringing", "idle", "blink"], 420],
      voicemail: [["talk", "idle"], 340],
      transfer: [["waving", "talk", "idle"], 380],
      mute: [["sleeping", "idle"], 900],
      speaker: [["talk", "idle"], 200],
      "low-battery": [["blink", "idle"], 560],
      charging: [["idle", "blink", "celebrating"], 640],
      update: [["thinking", "talk", "idle"], 420],
      sync: [["thinking", "idle"], 400],
      offline: [["ringing", "blink"], 700],
      online: [["celebrating", "waving"], 360],
      night: [["sleeping", "blink"], 1100],
      sunrise: [["waving", "celebrating", "talk"], 420]
    };
    /* Smooth motion engine.
       What was wrong: one <img> whose src was hard-swapped every
       150-950ms, so every frame change was a visible cut, and CSS
       keyframes restarted on each state change.
       Now: two stacked layers crossfade (opacity, ease-in-out), and
       the body moves on requestAnimationFrame with continuous
       sine physics (bob + sway + breath + squash) whose amplitude
       and tempo blend toward each state's target, so nothing jumps. */
    var motion = document.createElement("span");
    motion.className = "pia-motion";
    var layerB = img.cloneNode(false);
    layerB.className = "pia-layer pia-layer-b";
    img.className = "pia-layer pia-layer-a";
    el.insertBefore(motion, img);
    motion.appendChild(img);
    motion.appendChild(layerB);
    var front = img, back = layerB, currentFrame = null;
    var fadeAnim = null;
    function showFrame(frame, fadeMs) {
      if (!frame || frame === currentFrame) return;
      currentFrame = frame;
      preload(frame);
      back.src = frameUrl(frame);
      back.style.transition = "none"; front.style.transition = "none";
      if (tier === 0 || !fadeMs) {
        back.style.opacity = "1"; front.style.opacity = "0"; fadeAnim = null;
      } else {
        /* Opacity is driven per animation frame (60fps on tier 2,
           30fps on tier 1) with a smoothstep curve, so the melt
           itself has frames, not just the poses. */
        fadeAnim = { start: performance.now(), dur: fadeMs };
        back.style.opacity = "0"; front.style.opacity = "1";
      }
      var t = front; front = back; back = t;
    }
    /* Per-state body physics: bob px, sway deg, tempo Hz, squash. */
    var PIA_MOTION = {
      idle:[3,1.2,0.22,0.008], listening:[2.5,1.6,0.3,0.008],
      talking:[2.5,1.2,0.45,0.012], calling:[2.5,1.2,0.45,0.012],
      ringing:[1.2,2.5,1.1,0.008], connecting:[1.2,2,0.9,0.008],
      error:[1,2,1.3,0.008], waving:[3,2.5,0.4,0.01], morning:[3,2.5,0.38,0.01],
      reminder:[4,3.5,0.8,0.015], waking:[3,2.5,0.6,0.012],
      thinking:[2,2.6,0.35,0.008], searching:[2,2.6,0.4,0.008],
      working:[2.5,2,0.8,0.015], waiting:[2,2,0.3,0.008],
      approval:[2,2.4,0.35,0.008], making:[5,3,0.9,0.025],
      celebrating:[6,2,0.6,0.025], milestone:[6,2,0.65,0.025],
      success:[5,2,0.55,0.02], dance:[5,3,0.7,0.025],
      sleeping:[1.5,0.6,0.14,0.02], sleepy:[1.8,0.8,0.18,0.018],
      "on-hold":[1.8,0.8,0.2,0.015], blink:[3,1.2,0.22,0.008]
    };
    var motionTarget = PIA_MOTION.idle, motionNow = PIA_MOTION.idle.slice();
    var phase = 0, lastT = 0, rafId = null, frameCount = 0, dtSum = 0, swayNow = 0;
    function tickMotion(t) {
      rafId = window.requestAnimationFrame(tickMotion);
      if (document.hidden) { lastT = t; return; }
      var rawDt = (t - lastT) / 1000;
      var dt = Math.min(0.05, rawDt || 0.016);
      lastT = t;
      /* FPS watchdog: a struggling device steps itself down. */
      if (rawDt > 0 && rawDt < 0.25) { dtSum += rawDt; frameCount += 1; }
      if (frameCount >= 90) {
        var avg = dtSum / frameCount; dtSum = 0; frameCount = 0;
        if (avg > 0.026 && tier === 2) { tier = 1; playSeq(el.getAttribute("data-pia-state") || "idle"); }
        else if (avg > 0.04 && tier === 1) { tier = 0; fadeAnim = null; front.style.opacity = "1"; back.style.opacity = "0"; }
      }
      if (!fadeAnim && t - (tickMotion._paint||0) < (tier === 1 ? 50 : 33)) return;
      tickMotion._paint = t;
      if (fadeAnim) {
        var p = Math.min(1, (t - fadeAnim.start) / fadeAnim.dur);
        var e = p * p * p * (p * (p * 6 - 15) + 10); /* smootherstep */
        front.style.opacity = String(e);
        back.style.opacity = String(1 - e);
        if (p >= 1) fadeAnim = null;
      }
      if (tier === 0) return;
      /* Blend physics toward the state target: no jumps on change. */
      var k = 1 - Math.exp(-dt * 2.1);
      for (var i = 0; i < 4; i++) motionNow[i] += (motionTarget[i] - motionNow[i]) * k;
      phase += dt * motionNow[2] * Math.PI * 2;
      var bob = Math.sin(phase) * motionNow[0];
      /* Secondary motion: sway lags the body like a scarf would. */
      var swayTarget = Math.sin(phase * 0.5 + 0.6) * motionNow[1];
      swayNow += (swayTarget - swayNow) * (1 - Math.exp(-dt * 3.4));
      var sway = swayNow;
      var squash = 1 + Math.sin(phase + Math.PI / 2) * motionNow[3];
      motion.style.transform = "translate3d(0," + bob.toFixed(2) + "px,0) rotate(" +
        sway.toFixed(2) + "deg) scale(" + (2 - squash).toFixed(4) + "," + squash.toFixed(4) + ")";
    }
    if (!reduced) rafId = window.requestAnimationFrame(tickMotion);
    var seqTimer = null, seqIdx = 0, blinkTimer = null;
    function playSeq(state) {
      window.clearInterval(seqTimer); seqTimer = null; seqIdx = 0;
      window.clearTimeout(blinkTimer);
      /* One light path for every device (washing-machine rule):
         12-16KB frames for all tiers. The old tier-2 animated
         WebPs were 232-328KB per state and stuttered on swap. */
      motionTarget = PIA_MOTION[state] || [3, 1.6, 0.4, 0.012];
      var seq = PIA_SEQ[state];
      if (!seq) { showFrame(PIA_FRAME[state], 160); return; }
      /* Short melt only (MOTION.md): a long crossfade shows two
         ghost Pias at once. Body physics carries the smoothness. */
      var frames = seq[0], interval = seq[1];
      frames.forEach(preload);
      var fade = Math.max(80, Math.min(160, seq[1] * 0.32));
      showFrame(frames[0], fade);
      if (reduced || document.hidden) return;
      seqTimer = window.setInterval(function () {
        seqIdx = (seqIdx + 1) % frames.length;
        showFrame(frames[seqIdx], fade);
      }, interval);
      /* Natural blink layered over calm states: every 2.4-5s,
         130ms close, 160ms open, both crossfaded. */
      if (["idle","listening","coffee","driving","charging"].indexOf(state) !== -1) {
        var blink = function () {
          blinkTimer = window.setTimeout(function () {
            if (el.getAttribute("data-pia-state") !== state) return;
            showFrame("blink", 130);
            blinkTimer = window.setTimeout(function () {
              if (el.getAttribute("data-pia-state") === state) showFrame(seq[0][0], 160);
              blink();
            }, 290);
          }, 2400 + Math.random() * 2600);
        };
        blink();
      }
    }
    function set(state, holdMs) {
      if (!PIA_FRAME[state]) return;
      el.setAttribute("data-pia-state", state);
      playSeq(state);
      if (holdMs) holdUntil = Date.now() + holdMs;
    }
    window.piaState = set;
    function base() {
      if (reduced || Date.now() < holdUntil) return;
      set("talking", 2400);
      baseTimer = window.setTimeout(function () {
        if (Date.now() < holdUntil) return base();
        set("idle");
        baseTimer = window.setTimeout(function () {
          if (Date.now() < holdUntil) return base();
          set("blink", 350);
          baseTimer = window.setTimeout(base, 600);
        }, 5200);
      }, 2700);
    }
    function wake() {
      window.clearTimeout(idleTimer); window.clearTimeout(sleepTimer);
      if (reduced) return;
      idleTimer = window.setTimeout(function () { set("sleepy", 24000); }, 25000);
      sleepTimer = window.setTimeout(function () { set("sleeping", 600000); }, 50000);
    }
    var lastWake = 0;
    ["pointerdown", "keydown", "scroll"].forEach(function (ev) {
      window.addEventListener(ev, function () {
        var st = el.getAttribute("data-pia-state");
        if (st === "sleeping" || st === "sleepy") { set("waking", 900); window.setTimeout(base, 950); }
        var now = Date.now();
        if (now - lastWake > 1000) { lastWake = now; wake(); }
      }, { passive: true });
    });
    el.addEventListener("click", function () {
      clicks += 1;
      set("waving", 2200);
      window.setTimeout(base, 2400);
    });
    document.addEventListener("visibilitychange", function () {
      if (document.hidden) { window.clearInterval(seqTimer); window.clearTimeout(blinkTimer); set("sleeping", 600000); }
      else { set("waking", 900); window.setTimeout(base, 950); wake(); }
    });
    window.addEventListener("offline", function () { set("offline", 3000); });
    window.addEventListener("online", function () { set("online", 1600); window.setTimeout(base, 1700); });
    document.querySelectorAll("[data-call-toggle]").forEach(function (btn) {
      btn.addEventListener("click", function () {
        var on = btn.getAttribute("aria-pressed") === "true";
        if (btn.getAttribute("data-call-toggle") === "mute") set(on ? "mute" : "listening", 2400);
        else set(on ? "speaker" : "idle", 2400);
        window.setTimeout(base, 2500);
      });
    });
    document.querySelectorAll(".speech-you").forEach(function (a) {
      a.addEventListener("click", function () { set("success", 1200); });
      a.addEventListener("mouseenter", function () { set("listening", 1200); });
    });
    document.querySelectorAll(".lang-menu a").forEach(function (a) {
      a.addEventListener("click", function () { set("connecting", 1200); });
    });
    var board = document.querySelector("[data-game]");
    if (board) {
      var seenMatched = 0;
      new MutationObserver(function () {
        var matched = board.querySelectorAll(".matched").length;
        var flipped = board.querySelectorAll(".flipped").length;
        if (matched > seenMatched) {
          seenMatched = matched;
          if (matched >= board.children.length && board.children.length) set("milestone", 4000);
          else set("success", 1600);
        } else if (flipped >= 2) set("error", 900);
        else if (flipped === 1) set("thinking", 900);
      }).observe(board, { subtree: true, attributes: true, attributeFilter: ["class"] });
      var reset = document.querySelector("[data-game-reset]");
      if (reset) reset.addEventListener("click", function () { seenMatched = 0; set("making", 1600); });
    }
    /* Arrival: she wakes, greets, then the chapter sets her first job. */
    var page = document.body.getAttribute("data-page") || "";
    var hour = new Date().getHours();
    if (page === "root") { set("ringing"); return; }
    set("waking", 800);
    window.setTimeout(function () {
      if (hour >= 5 && hour < 7) set("sunrise", 2000);
      else if (hour >= 5 && hour < 11) set("morning", 2000);
      else if (hour >= 22 || hour < 5) set("night", 2000);
      else if (hour >= 12 && hour < 14) set("hungry", 2000);
      else set("waving", 1600);
      window.setTimeout(function () {
        var first = { calls: "calling", "home-device": "working", connectors: "searching",
          plans: "approval", privacy: "thinking", faq: "searching",
          impressum: "typing", datenschutz: "typing", game: "making", home: "reminder",
          everything: "idea", docs: "reading", quickstart: "calendar",
          line: "waiting-call", platforms: "sync" }[page];
        if (first) set(first, 2800);
        window.setTimeout(base, 2900);
      }, 1700);
    }, 850);
    if (navigator.getBattery) {
      navigator.getBattery().then(function (bat) {
        function batt() {
          if (bat.charging) set("charging", 2000);
          else if (bat.level <= 0.15) set("low-battery", 3000);
        }
        bat.addEventListener("chargingchange", batt);
        bat.addEventListener("levelchange", batt);
      }).catch(function () {});
    }
    wake();
  }


  /* ---- Download: copy SHA-256, sticky bar on phones ---- */
  function initDownloadTools() {
    var meta = document.querySelector(".download-meta code");
    if (meta && navigator.clipboard) {
      var btn = document.createElement("button");
      btn.type = "button";
      btn.className = "copy-hash";
      btn.textContent = "SHA-256 kopieren / Copy";
      btn.addEventListener("click", function () {
        navigator.clipboard.writeText(meta.textContent.trim()).then(function () {
          btn.textContent = "✓";
          window.setTimeout(function () { btn.textContent = "SHA-256 kopieren / Copy"; }, 1600);
        }).catch(function () {});
      });
      meta.parentNode.appendChild(btn);
    }
    var page = document.body.getAttribute("data-page") || "";
    if (page === "download" || page === "root") return;
    try { if (window.sessionStorage.getItem("pia-bar-off")) return; } catch (err) {}
    var lang = (document.documentElement.lang || "de").slice(0, 2);
    var bar = document.createElement("div");
    bar.className = "sticky-download";
    var link = document.createElement("a");
    link.href = "/" + lang + "/download/";
    link.textContent = document.querySelector(".header-download")
      ? document.querySelector(".header-download").textContent : "Download";
    var close = document.createElement("button");
    close.type = "button";
    close.setAttribute("aria-label", "×");
    close.textContent = "×";
    close.addEventListener("click", function () {
      bar.remove();
      document.body.classList.remove("has-sticky-download");
      try { window.sessionStorage.setItem("pia-bar-off", "1"); } catch (err) {}
    });
    bar.appendChild(link);
    bar.appendChild(close);
    document.body.appendChild(bar);
    /* Never cover the hero: appear only once it is scrolled past. */
    var hero = document.querySelector(".hero");
    function syncBar() {
      var past = hero ? hero.getBoundingClientRect().bottom < 0
                      : window.scrollY > 600;
      bar.classList.toggle("show", past);
      document.body.classList.toggle("has-sticky-download", past);
    }
    window.addEventListener("scroll", syncBar, { passive: true });
    syncBar();
  }

  function init() {
    maybeRedirectFromRoot();
    bindLangMenu();
    bindLanguageChoice();
    bindNav();
    initCall();
    initPia();
    document.querySelectorAll("[data-game]").forEach(initGame);
    initDownloadTools();
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", init);
  } else {
    init();
  }
})();
