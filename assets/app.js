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
    Object.keys(PIA_FRAME).forEach(function (k) {
      var pre = new Image(); pre.src = "/assets/pia/orig-" + PIA_FRAME[k] + ".svg?v=4";
    });
    var holdUntil = 0, baseTimer = null, idleTimer = null, sleepTimer = null, clicks = 0;
    /* Real frame animation: each state flips between sprite frames at
       its own pace, so the eye sees her move, not a still picture. */
    var PIA_SEQ = {
      talking: [["talk", "idle", "talk", "blink"], 170],
      typing: [["talk", "idle"], 150],
      calling: [["talk", "idle", "ringing", "idle"], 220],
      ringing: [["ringing", "idle"], 190],
      connecting: [["ringing", "idle", "blink"], 240],
      error: [["ringing", "idle"], 160],
      waving: [["waving", "idle", "waving", "blink"], 300],
      morning: [["waving", "idle", "waving", "blink"], 320],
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
      idle: [["idle", "idle", "blink", "idle", "idle", "talk"], 750],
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
    function showFrame(frame, fadeMs) {
      if (!frame || frame === currentFrame) return;
      currentFrame = frame;
      back.src = "/assets/pia/orig-" + frame + ".svg?v=4";
      back.style.transitionDuration = (reduced ? 0 : fadeMs) + "ms";
      front.style.transitionDuration = (reduced ? 0 : fadeMs) + "ms";
      back.style.opacity = "1";
      front.style.opacity = "0";
      var t = front; front = back; back = t;
    }
    /* Per-state body physics: bob px, sway deg, tempo Hz, squash. */
    var PIA_MOTION = {
      idle:[3,1.2,0.22,0.008], listening:[2.5,1.6,0.3,0.008],
      talking:[3.5,1.8,0.9,0.02], calling:[3.5,1.8,0.9,0.02],
      ringing:[1.5,4.5,2.2,0.01], connecting:[1.5,3.5,1.8,0.01],
      error:[1,3,2.6,0.01], waving:[4,4,0.7,0.015], morning:[4,4,0.65,0.015],
      reminder:[4,3.5,0.8,0.015], waking:[3,2.5,0.6,0.012],
      thinking:[2,2.6,0.35,0.008], searching:[2,2.6,0.4,0.008],
      working:[2.5,2,0.8,0.015], waiting:[2,2,0.3,0.008],
      approval:[2,2.4,0.35,0.008], making:[5,3,0.9,0.025],
      celebrating:[9,3,1.1,0.04], milestone:[9,3,1.2,0.04],
      success:[7,2.5,1,0.035], dance:[8,5,1.3,0.04],
      sleeping:[1.5,0.6,0.14,0.02], sleepy:[1.8,0.8,0.18,0.018],
      "on-hold":[1.8,0.8,0.2,0.015], blink:[3,1.2,0.22,0.008]
    };
    var motionTarget = PIA_MOTION.idle, motionNow = PIA_MOTION.idle.slice();
    var phase = 0, lastT = 0, rafId = null;
    function tickMotion(t) {
      rafId = window.requestAnimationFrame(tickMotion);
      if (document.hidden) { lastT = t; return; }
      var dt = Math.min(0.05, (t - lastT) / 1000 || 0.016);
      lastT = t;
      /* Blend physics toward the state target: no jumps on change. */
      var k = 1 - Math.exp(-dt * 3.2);
      for (var i = 0; i < 4; i++) motionNow[i] += (motionTarget[i] - motionNow[i]) * k;
      phase += dt * motionNow[2] * Math.PI * 2;
      var bob = Math.sin(phase) * motionNow[0];
      var sway = Math.sin(phase * 0.5 + 0.6) * motionNow[1];
      var squash = 1 + Math.sin(phase + Math.PI / 2) * motionNow[3];
      motion.style.transform = "translate3d(0," + bob.toFixed(2) + "px,0) rotate(" +
        sway.toFixed(2) + "deg) scale(" + (2 - squash).toFixed(4) + "," + squash.toFixed(4) + ")";
    }
    if (!reduced) rafId = window.requestAnimationFrame(tickMotion);
    var seqTimer = null, seqIdx = 0, blinkTimer = null;
    function playSeq(state) {
      window.clearInterval(seqTimer); seqTimer = null; seqIdx = 0;
      window.clearTimeout(blinkTimer);
      motionTarget = PIA_MOTION[state] || [3, 1.6, 0.4, 0.012];
      var seq = PIA_SEQ[state];
      if (!seq) { showFrame(PIA_FRAME[state], 320); return; }
      /* Fade lasts most of the frame interval: frames melt into
         each other instead of cutting. Talk frames blend 150ms so
         the beak opens gradually, never snaps. */
      var fade = Math.max(140, Math.min(420, seq[1] * 0.82));
      showFrame(seq[0][0], fade);
      if (reduced || document.hidden) return;
      seqTimer = window.setInterval(function () {
        seqIdx = (seqIdx + 1) % seq[0].length;
        showFrame(seq[0][seqIdx], fade);
      }, seq[1]);
      /* Natural blink layered over calm states: every 2.4-5s,
         130ms close, 160ms open, both crossfaded. */
      if (["idle","listening","coffee","driving","charging"].indexOf(state) !== -1) {
        var blink = function () {
          blinkTimer = window.setTimeout(function () {
            if (el.getAttribute("data-pia-state") !== state) return;
            showFrame("blink", 130);
            blinkTimer = window.setTimeout(function () {
              if (el.getAttribute("data-pia-state") === state) showFrame(seq[0][seqIdx], 160);
              blink();
            }, 190);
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
      set("talking", 2600);
      baseTimer = window.setTimeout(function () {
        if (Date.now() < holdUntil) return base();
        set("idle");
        baseTimer = window.setTimeout(function () {
          if (Date.now() < holdUntil) return base();
          set("blink", 220);
          baseTimer = window.setTimeout(base, 240);
        }, 3400);
      }, 2700);
    }
    function wake() {
      window.clearTimeout(idleTimer); window.clearTimeout(sleepTimer);
      if (reduced) return;
      idleTimer = window.setTimeout(function () { set("sleepy", 24000); }, 25000);
      sleepTimer = window.setTimeout(function () { set("sleeping", 600000); }, 50000);
    }
    ["pointerdown", "keydown", "scroll"].forEach(function (ev) {
      window.addEventListener(ev, function () {
        var st = el.getAttribute("data-pia-state");
        if (st === "sleeping" || st === "sleepy") { set("waking", 900); window.setTimeout(base, 950); }
        wake();
      }, { passive: true });
    });
    el.addEventListener("click", function () {
      clicks += 1;
      if (clicks % 3 === 0) set("dance", 2600); else set("waving", 1600);
      window.setTimeout(base, 2700);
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

  function init() {
    maybeRedirectFromRoot();
    bindLangMenu();
    bindLanguageChoice();
    bindNav();
    initCall();
    initPia();
    document.querySelectorAll("[data-game]").forEach(initGame);
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", init);
  } else {
    init();
  }
})();
