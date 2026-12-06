/* Rare Drop — screens, game flow and saved progress.
 *
 * Loads after data/bank.js, js/match.js, js/sim.js and js/pick.js.
 * Everything is stored in localStorage under "rd.*" keys.
 */
(function () {
  "use strict";

  function $(id) { return document.getElementById(id); }

  var BANK = window.RARE_DROP_BANK, M = window.RDMatch, S = window.RDSim, P = window.RDPick;
  if (!BANK || !M || !S || !P) {
    var be = $("boot-error");
    if (be) be.hidden = false;
    return;
  }

  /* ------------------------------------------------------------------ data */

  var E = BANK.e, Q = BANK.q, KINDS = BANK.kinds || [];
  var BYID = {};
  Q.forEach(function (q) { BYID[q.id] = q; });
  var PICKER = P.create(Q);
  var PER = P.PER_GAME, MAXPTS = PER * 100;
  var EPOCH = "2026-12-01";

  var TIERS = [
    { name: "COMMON", short: "COMMON", pts: 10, emoji: "⬜", blurb: "Plenty of players said this one." },
    { name: "LOWBALLED", short: "LOWBALLED", pts: 15, emoji: "🟫", blurb: "Sounds like a deep cut, but loads of players had the same idea." },
    { name: "RARE DROP!", short: "RARE", pts: 30, emoji: "🟦", blurb: "A less common pick." },
    { name: "VERY RARE DROP!", short: "VERY RARE", pts: 60, emoji: "🟪", blurb: "Few players thought of this." },
    { name: "CRAZY RARE DROP!", short: "CRAZY RARE", pts: 85, emoji: "🟥", blurb: "Hardly anyone said this." },
    { name: "RNGESUS DROP!", short: "RNGESUS", pts: 100, emoji: "🌈", blurb: "The rarest answer on this loot table." }
  ];
  var MISS = { name: "NO DROP", short: "MISS", pts: 0, emoji: "⬛" };
  function tierOf(t) { return t >= 0 ? TIERS[t] : MISS; }

  var BANDS = [
    { min: 0, max: 150, name: "Hub Wanderer", cls: "b0" },
    { min: 151, max: 250, name: "Bazaar Flipper", cls: "b1" },
    { min: 251, max: 350, name: "Dungeon Regular", cls: "b2" },
    { min: 351, max: 449, name: "Sweat", cls: "b3" },
    { min: 450, max: MAXPTS, name: "RNGesus' Chosen", cls: "b4" }
  ];
  function bandOf(score) {
    var b = BANDS[0];
    BANDS.forEach(function (x) { if (score >= x.min) b = x; });
    return b;
  }

  var PACKS = [
    { k: "slayer", name: "Slayer", topics: ["Slayer"] },
    { k: "dungeons", name: "Dungeons", topics: ["Dungeons"] },
    { k: "combat", name: "Combat", topics: ["Combat"] },
    { k: "items", name: "Items & Gear", topics: ["Items"] },
    { k: "mining", name: "Mining", topics: ["Mining"] },
    { k: "fishing", name: "Fishing", topics: ["Fishing"] },
    { k: "farming", name: "Farming & Garden", topics: ["Farming", "Garden"] },
    { k: "foraging", name: "Foraging", topics: ["Foraging"] },
    { k: "hunting", name: "Hunting", topics: ["Hunting"] },
    { k: "pets", name: "Pets", topics: ["Pets"] },
    { k: "enchanting", name: "Enchanting", topics: ["Enchanting"] },
    { k: "npcs", name: "NPCs & Places", topics: ["NPCs", "Places"] },
    { k: "crimson", name: "Crimson Isle", topics: ["Crimson Isle"] },
    { k: "rift", name: "The Rift", topics: ["Rift"] },
    { k: "events", name: "Events & Economy", topics: ["Events", "Economy"] },
    { k: "words", name: "Wordplay", topics: ["Wordplay"] }
  ];
  (function () {
    var covered = {}, topics = {};
    PACKS.forEach(function (p) { p.topics.forEach(function (t) { covered[t] = 1; }); });
    Q.forEach(function (q) { topics[q.c] = 1; });
    Object.keys(topics).forEach(function (t) {
      if (!covered[t]) PACKS.push({ k: t.toLowerCase().replace(/\W+/g, "-"), name: t, topics: [t] });
    });
    PACKS.forEach(function (p) { p.pool = Q.filter(function (q) { return p.topics.indexOf(q.c) >= 0; }); });
    PACKS = PACKS.filter(function (p) { return p.pool.length >= PER; });
  })();
  var PACK = {};
  PACKS.forEach(function (p) { PACK[p.k] = p; });

  var RARITY_CLS = {
    "COMMON": "r-common", "UNCOMMON": "r-uncommon", "RARE": "r-rare", "EPIC": "r-epic",
    "LEGENDARY": "r-legendary", "MYTHIC": "r-mythic", "DIVINE": "r-divine", "SPECIAL": "r-special",
    "VERY SPECIAL": "r-special", "SUPREME": "r-supreme", "ADMIN": "r-admin"
  };
  var RARITY_RE = /^(VERY SPECIAL|UNCOMMON|COMMON|RARE|EPIC|LEGENDARY|MYTHIC|DIVINE|SPECIAL|SUPREME|ADMIN)\b/;

  /* --------------------------------------------------------------- storage */

  var store = {
    get: function (k, d) {
      try { var v = localStorage.getItem("rd." + k); return v == null ? d : JSON.parse(v); } catch (e) { return d; }
    },
    set: function (k, v) { try { localStorage.setItem("rd." + k, JSON.stringify(v)); } catch (e) { /* storage full or blocked */ } },
    del: function (k) { try { localStorage.removeItem("rd." + k); } catch (e) { /* ignore */ } },
    wipe: function () {
      try {
        Object.keys(localStorage).forEach(function (k) { if (k.indexOf("rd.") === 0) localStorage.removeItem(k); });
      } catch (e) { /* ignore */ }
    }
  };

  var settings = Object.assign({ timer: 25, sound: true, pool: "mixed" }, store.get("settings", {}));
  function saveSettings() { store.set("settings", settings); }

  /* ----------------------------------------------------------------- utils */

  function pad(n) { return (n < 10 ? "0" : "") + n; }
  function dateKey(d) {
    d = d || new Date();
    return d.getFullYear() + "-" + pad(d.getMonth() + 1) + "-" + pad(d.getDate());
  }
  function keyDate(k) { var p = k.split("-"); return new Date(+p[0], +p[1] - 1, +p[2]); }
  function addDays(k, n) { var d = keyDate(k); d.setDate(d.getDate() + n); return dateKey(d); }
  function today() { return dateKey(new Date()); }
  function dayNumber(k) { return Math.round((keyDate(k) - keyDate(EPOCH)) / 864e5) + 1; }
  function prettyDate(k) {
    return keyDate(k).toLocaleDateString("en-US", { weekday: "short", month: "short", day: "numeric" });
  }
  function untilMidnight() {
    var n = new Date();
    return new Date(n.getFullYear(), n.getMonth(), n.getDate() + 1) - n;
  }
  function hms(ms) {
    var s = Math.max(0, Math.floor(ms / 1000));
    return pad(Math.floor(s / 3600)) + ":" + pad(Math.floor(s / 60) % 60) + ":" + pad(s % 60);
  }
  function fmt(n) { return Math.round(n).toLocaleString("en-US"); }
  function coins(pts) {
    var c = pts * 100000;
    if (c >= 1e9) return (c / 1e9).toFixed(2).replace(/\.?0+$/, "") + "B";
    if (c >= 1e6) return (c / 1e6).toFixed(1).replace(/\.0$/, "") + "M";
    if (c >= 1e3) return Math.round(c / 1e3) + "k";
    return String(c);
  }
  function pct(share) {
    var p = share / 1e4;
    if (p >= 10) return Math.round(p) + "%";
    if (p >= 0.1) return p.toFixed(1) + "%";
    return p > 0 ? "<0.1%" : "0%";
  }
  function esc(s) {
    return String(s).replace(/[&<>"']/g, function (c) {
      return { "&": "&amp;", "<": "&lt;", ">": "&gt;", "\"": "&quot;", "'": "&#39;" }[c];
    });
  }
  function reducedMotion() {
    return window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  }
  function plural(n, one, many) { return fmt(n) + " " + (n === 1 ? one : (many || one + "s")); }

  function ansName(q, i) { return E[q.a[i][0]][0]; }
  function kindLabel(e) { return KINDS[e[2]] || ""; }

  /* The toast is a popover where supported, so it still shows above an open dialog. */
  function toast(msg) {
    var t = $("toast");
    t.textContent = msg;
    if (typeof t.showPopover === "function") {
      try { if (t.matches(":popover-open")) t.hidePopover(); t.showPopover(); } catch (e) { /* not supported */ }
    }
    t.classList.remove("show");
    void t.offsetWidth;
    t.classList.add("show");
    clearTimeout(toast.h);
    toast.h = setTimeout(function () {
      t.classList.remove("show");
      if (typeof t.hidePopover === "function") { try { t.hidePopover(); } catch (e) { /* already hidden */ } }
    }, 2800);
  }

  /* ------------------------------------------------------------ pixel font */

  var GLYPHS = {
    "A": [".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    "B": ["####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."],
    "C": [".###.", "#...#", "#....", "#....", "#....", "#...#", ".###."],
    "D": ["####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."],
    "E": ["#####", "#....", "#....", "####.", "#....", "#....", "#####"],
    "F": ["#####", "#....", "#....", "####.", "#....", "#....", "#...."],
    "G": [".###.", "#...#", "#....", "#.###", "#...#", "#...#", ".####"],
    "H": ["#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    "I": ["###", ".#.", ".#.", ".#.", ".#.", ".#.", "###"],
    "J": ["..###", "...#.", "...#.", "...#.", "#..#.", "#..#.", ".##.."],
    "K": ["#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"],
    "L": ["#....", "#....", "#....", "#....", "#....", "#....", "#####"],
    "M": ["#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"],
    "N": ["#...#", "#...#", "##..#", "#.#.#", "#..##", "#...#", "#...#"],
    "O": [".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."],
    "P": ["####.", "#...#", "#...#", "####.", "#....", "#....", "#...."],
    "Q": [".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"],
    "R": ["####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"],
    "S": [".####", "#....", "#....", ".###.", "....#", "....#", "####."],
    "T": ["#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."],
    "U": ["#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."],
    "V": ["#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."],
    "W": ["#...#", "#...#", "#...#", "#.#.#", "#.#.#", "#.#.#", ".#.#."],
    "X": ["#...#", "#...#", ".#.#.", "..#..", ".#.#.", "#...#", "#...#"],
    "Y": ["#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."],
    "Z": ["#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"],
    "0": [".###.", "#...#", "#..##", "#.#.#", "##..#", "#...#", ".###."],
    "1": ["..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."],
    "2": [".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"],
    "3": ["####.", "....#", "....#", ".###.", "....#", "....#", "####."],
    "4": ["...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."],
    "5": ["#####", "#....", "####.", "....#", "....#", "#...#", ".###."],
    "6": ["..##.", ".#...", "#....", "####.", "#...#", "#...#", ".###."],
    "7": ["#####", "....#", "...#.", "..#..", ".#...", ".#...", ".#..."],
    "8": [".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."],
    "9": [".###.", "#...#", "#...#", ".####", "....#", "...#.", ".##.."],
    " ": ["...", "...", "...", "...", "...", "...", "..."],
    "!": ["#", "#", "#", "#", "#", ".", "#"],
    ".": [".", ".", ".", ".", ".", ".", "#"],
    ":": [".", "#", ".", ".", ".", "#", "."],
    "'": ["#", "#", ".", ".", ".", ".", "."],
    "-": ["...", "...", "...", "###", "...", "...", "..."],
    "+": [".....", "..#..", "..#..", "#####", "..#..", "..#..", "....."],
    "/": ["....#", "...#.", "...#.", "..#..", ".#...", ".#...", "#...."],
    "?": [".###.", "#...#", "....#", "...#.", "..#..", ".....", "..#.."],
    "#": [".#.#.", ".#.#.", "#####", ".#.#.", "#####", ".#.#.", ".#.#."],
    "%": ["##..#", "##..#", "...#.", "..#..", ".#...", "#..##", "#..##"],
    "∞": [".......", ".##.##.", "#..#..#", "#..#..#", "#..#..#", ".##.##.", "......."]
  };
  var ICONS = {
    stats: ["......##", "......##", "...##.##", "...##.##", "##.##.##", "##.##.##", "########"],
    gear: ["...###...", ".#.###.#.", "..#####..", "####.####", "###...###", "####.####", "..#####..", ".#.###.#.", "...###..."],
    help: [".###.", "#...#", "....#", "...#.", "..#..", ".....", "..#.."],
    close: ["#...#", ".#.#.", "..#..", ".#.#.", "#...#"]
  };
  var RAINBOW = ["#FF5555", "#FFAA00", "#FFFF55", "#55FF55", "#55FFFF", "#5555FF", "#FF55FF", "#FF5555"];
  var pxSeq = 0;

  function pxPath(rows, ox) {
    var d = "";
    for (var r = 0; r < rows.length; r++) {
      for (var c = 0; c < rows[r].length; c++) {
        if (rows[r].charAt(c) === "#") d += "M" + (ox + c) + " " + r + "h1v1h-1z";
      }
    }
    return d;
  }

  function pxSVG(d, W, H, o) {
    var s = o.scale || 3, fill = "currentColor", defs = "";
    if (o.rainbow) {
      var id = "rbw" + (++pxSeq), stops = "";
      RAINBOW.forEach(function (c, i) { stops += '<stop offset="' + (i / (RAINBOW.length - 1)).toFixed(3) + '" stop-color="' + c + '"/>'; });
      defs = '<defs><linearGradient id="' + id + '" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="28" y2="0" spreadMethod="repeat">' + stops +
        (reducedMotion() ? "" : '<animateTransform attributeName="gradientTransform" type="translate" from="0 0" to="28 0" dur="1.4s" repeatCount="indefinite"/>') +
        "</linearGradient></defs>";
      fill = "url(#" + id + ")";
    }
    return '<svg class="px' + (o.cls ? " " + o.cls : "") + '" viewBox="0 0 ' + W + " " + H + '" width="' + W * s + '" height="' + H * s +
      '" shape-rendering="crispEdges" aria-hidden="true" focusable="false">' + defs +
      '<path class="px-sh" transform="translate(1 1)" d="' + d + '"/><path fill="' + fill + '" d="' + d + '"/></svg>';
  }

  /* Blocky text drawn from the 5x7 glyphs above, with a hard drop shadow. */
  function pixel(text, o) {
    o = o || {};
    var x = 0, d = "";
    String(text).toUpperCase().split("").forEach(function (ch) {
      var g = GLYPHS[ch] || GLYPHS[" "];
      d += pxPath(g, x);
      x += g[0].length + 1;
    });
    return pxSVG(d, Math.max(x, 2), 8, o);
  }

  function icon(name, o) {
    var g = ICONS[name];
    return pxSVG(pxPath(g, 0), g[0].length + 1, g.length + 1, o || {});
  }

  /* ----------------------------------------------------------------- sound */

  var Sound = (function () {
    var ctx = null;
    function ac() {
      if (!ctx) {
        var C = window.AudioContext || window.webkitAudioContext;
        if (!C) return null;
        try { ctx = new C(); } catch (e) { return null; }
      }
      if (ctx.state === "suspended") ctx.resume();
      return ctx;
    }
    function tone(f, dur, type, vol, delay) {
      if (!settings.sound) return;
      var c = ac();
      if (!c) return;
      var t = c.currentTime + (delay || 0), o = c.createOscillator(), g = c.createGain();
      o.type = type || "square";
      o.frequency.setValueAtTime(f, t);
      g.gain.setValueAtTime(0.0001, t);
      g.gain.exponentialRampToValueAtTime(vol || 0.05, t + 0.008);
      g.gain.exponentialRampToValueAtTime(0.0001, t + dur);
      o.connect(g);
      g.connect(c.destination);
      o.start(t);
      o.stop(t + dur + 0.03);
    }
    function seq(notes, step, type, vol) {
      notes.forEach(function (f, i) { tone(f, step * 1.9, type, vol, i * step); });
    }
    var REVEAL = [
      [523, 659], [415, 392, 370], [523, 659, 784], [523, 659, 784, 1047],
      [587, 740, 880, 1175, 1480], [523, 659, 784, 1047, 1319, 1568, 2093, 2637]
    ];
    return {
      unlock: function () { if (settings.sound) ac(); },
      count: function () { tone(587, 0.08, "square", 0.03); },
      go: function () { tone(880, 0.14, "square", 0.035); },
      tick: function () { tone(1245, 0.045, "square", 0.022); },
      bad: function () { tone(155, 0.12, "sawtooth", 0.04); tone(116, 0.16, "sawtooth", 0.035, 0.07); },
      hint: function () { seq([659, 880], 0.07, "triangle", 0.06); },
      miss: function () { seq([392, 311, 233], 0.12, "triangle", 0.055); },
      reveal: function (t) {
        seq(REVEAL[t] || REVEAL[0], t >= 4 ? 0.075 : 0.09, t === 1 ? "sawtooth" : t >= 3 ? "square" : "triangle", t === 1 ? 0.03 : 0.045);
      }
    };
  })();

  /* ------------------------------------------------------------- choosing */

  function dailyIds(k) {
    var rng = S.rng("daily|" + k);
    return PICKER.pick(rng, { slots: P.SLOTS.mixed, brutalChance: 0.25 }).map(function (q) { return q.id; });
  }

  function seenMap() { return store.get("seen", {}); }
  function markSeen(id) {
    var s = seenMap();
    if (!s[id]) { s[id] = 1; store.set("seen", s); }
  }

  function runIds(packKey) {
    var pool = packKey ? PACK[packKey].pool : Q;
    var seen = seenMap();
    var fresh = pool.filter(function (q) { return !seen[q.id]; });
    if (fresh.length < PER) {
      pool.forEach(function (q) { delete seen[q.id]; });
      store.set("seen", seen);
      fresh = pool;
      toast(packKey ? "You've seen every prompt in this pack, so it's been reshuffled." : "You've seen every prompt in the game! Reshuffling.");
    }
    var rng = S.rng((Date.now() ^ Math.floor(Math.random() * 4294967296)) >>> 0);
    var opt = {
      pool: fresh,
      slots: P.SLOTS[settings.pool] || P.SLOTS.mixed,
      brutalChance: settings.pool === "casual" ? 0 : settings.pool === "sweaty" ? 0.5 : 0.2
    };
    if (packKey) { opt.maxFam = 2; opt.maxTopic = 99; }
    return PICKER.pick(rng, opt).map(function (q) { return q.id; });
  }

  /* ------------------------------------------------------------ game state */

  var G = null;   // the run on screen: {mode, pack, date, ids, qs, ans, salt}
  var R = null;   // the prompt on screen
  var view = "home";

  function hydrate(g) {
    var ids = [], qs = [], ans = [];
    g.ids.forEach(function (id, i) {
      var q = BYID[id];
      if (!q) return;
      ids.push(id);
      qs.push(q);
      var rec = g.ans[i];
      if (!rec) return;
      if (rec.a >= 0) {
        // answers are re-found by name, so a rebuilt bank can't shift them
        var idx = -1;
        for (var j = 0; j < q.a.length; j++) if (E[q.a[j][0]][0] === rec.n) { idx = j; break; }
        if (idx < 0) rec = { a: -1, t: -1, p: 0, w: rec.w };
        else rec = { a: idx, t: q.a[idx][1], p: TIERS[q.a[idx][1]].pts, w: rec.w, n: rec.n };
      }
      ans.push(rec);
    });
    g.ids = ids; g.qs = qs; g.ans = ans.slice(0, qs.length);
    return g;
  }

  function plain(g) {
    return { mode: g.mode, pack: g.pack || null, date: g.date || null, ids: g.ids, ans: g.ans, salt: g.salt };
  }

  function save() {
    if (!G) return;
    if (G.mode === "daily") {
      var all = store.get("daily", {});
      var rec = all[G.date] || {};
      rec.ids = G.ids;
      rec.ans = G.ans;
      if (G.done) { rec.done = true; rec.score = score(G); }
      all[G.date] = rec;
      store.set("daily", all);
    } else if (G.done) {
      store.del("run");
    } else {
      store.set("run", plain(G));
    }
  }

  function score(g) { return g.ans.reduce(function (s, a) { return s + (a.p || 0); }, 0); }

  function modeLabel(g) {
    if (g.mode === "daily") return "DAILY #" + dayNumber(g.date);
    if (g.mode === "pack") return (PACK[g.pack] ? PACK[g.pack].name : "Pack").toUpperCase();
    return "UNLIMITED";
  }

  /* ---------------------------------------------------------------- screens */

  function show(name) {
    ["home", "play", "results"].forEach(function (n) { $(n).hidden = n !== name; });
    view = name;
    document.body.setAttribute("data-view", name);
    window.scrollTo(0, 0);
  }

  function stopPrompt() {
    if (R) {
      cancelAnimationFrame(R.raf);
      R.phase = "done";
    }
  }

  function goHome() {
    stopPrompt();
    G = null; R = null;
    renderHome();
    show("home");
  }

  /* -------------------------------------------------------------- starting */

  function startDaily() {
    Sound.unlock();
    var k = today(), all = store.get("daily", {}), rec = all[k];
    if (rec && rec.done) {
      G = hydrate({ mode: "daily", date: k, ids: rec.ids, ans: rec.ans, salt: "d" + k });
      G.done = true;
      showResults(false);
      return;
    }
    if (!rec || !rec.ids) {
      rec = { ids: dailyIds(k), ans: [] };
      all[k] = rec;
      store.set("daily", all);
    }
    G = hydrate({ mode: "daily", date: k, ids: rec.ids, ans: rec.ans || [], salt: "d" + k });
    play();
  }

  function startRun(packKey) {
    Sound.unlock();
    stopPrompt();
    G = { mode: packKey ? "pack" : "unl", pack: packKey || null, ids: runIds(packKey), ans: [], salt: "u" };
    hydrate(G);
    save();
    play();
  }

  function resumeRun() {
    Sound.unlock();
    var cur = store.get("run", null);
    if (!cur || !cur.ids) { startRun(null); return; }
    G = hydrate(cur);
    if (G.ans.length >= G.qs.length) { G.done = true; finish(); return; }
    play();
  }

  /* ------------------------------------------------------------------ play */

  var RING = [];
  var BLOCKS = 25;

  function buildRing() {
    var svg = '<svg viewBox="0 0 60 60" class="ring-svg" aria-hidden="true" focusable="false">';
    for (var k = 0; k < BLOCKS; k++) {
      svg += '<rect class="blk" x="27.6" y="1.5" width="4.8" height="8.5" rx="0.6" transform="rotate(' + (k * 360 / BLOCKS).toFixed(2) + ' 30 30)"/>';
    }
    $("clock-ring").innerHTML = svg + "</svg>";
    RING = Array.prototype.slice.call($("clock-ring").querySelectorAll(".blk"));
  }

  function play() {
    show("play");
    $("play-mode").textContent = modeLabel(G);
    renderPips();
    renderRunningScore();
    if (G.ans.length >= G.qs.length) { finish(); return; }
    showPrompt(G.ans.length);
  }

  function renderPips() {
    var html = "";
    for (var i = 0; i < G.qs.length; i++) {
      var a = G.ans[i];
      var cls = a ? (a.t >= 0 ? "t" + a.t : "miss") : (R && R.i === i && R.phase !== "done" ? "now" : "");
      html += '<span class="pip ' + cls + '" title="' + (a ? esc(tierOf(a.t).short) : "Prompt " + (i + 1)) + '"></span>';
    }
    $("pips").innerHTML = html;
  }

  function renderRunningScore() { $("play-score").textContent = score(G); }

  function setClock(state, label) {
    $("clock").className = "clock " + state;
    $("clock-label").textContent = label;
  }

  function showPrompt(i) {
    stopPrompt();
    var q = G.qs[i];
    R = { i: i, q: q, ix: null, phase: "read", pending: null, lit: -1, secs: -1, shown: -1, total: settings.timer * 1000, raf: 0 };
    markSeen(q.id);

    $("prompt-topic").textContent = q.c;
    $("prompt-num").textContent = (i + 1) + " / " + G.qs.length;
    $("prompt-text").textContent = q.p;
    var note = $("prompt-note");
    note.textContent = q.n || "";
    note.hidden = !q.n;
    var card = $("prompt-card");
    card.classList.remove("enter");
    void card.offsetWidth;
    card.classList.add("enter");

    $("ask").hidden = false;
    $("reveal").hidden = true;
    var input = $("answer");
    input.value = "";
    input.disabled = false;
    setFeedback("", "");
    renderPips();

    RING.forEach(function (b) { b.classList.remove("off"); });
    if (!R.total) {
      R.phase = "run";
      setClock("c-zen", "NO TIMER");
      $("clock-num").innerHTML = pixel("∞", { scale: 3 });
    } else {
      R.readEnd = performance.now() + 3000;
      setClock("c-read", "TIMER STARTS IN");
    }
    try { input.focus({ preventScroll: true }); } catch (e) { input.focus(); }
    // build the matcher while the player reads
    setTimeout(function () { if (R && R.q === q && !R.ix) R.ix = buildIx(q); }, 0);
    R.raf = requestAnimationFrame(loop);
  }

  function buildIx(q) {
    return M.buildIndex(q.a.map(function (a) {
      var e = E[a[0]];
      return { name: e[0], aliases: e[3] || [], kind: kindLabel(e) };
    }), BANK.generic, { prompt: q.p, wordplay: /^(word|letter)/.test(q.f) });
  }

  function loop() {
    if (!R || R.phase === "done") return;
    var now = performance.now();
    if (R.phase === "read") {
      var left = Math.ceil((R.readEnd - now) / 1000);
      if (left !== R.shown && left > 0) {
        R.shown = left;
        $("clock-num").innerHTML = pixel(String(left), { scale: 3 });
        Sound.count();
      }
      if (now >= R.readEnd) {
        R.phase = "run";
        R.deadline = now + R.total;
        Sound.go();
      }
    }
    if (R.phase === "run" && R.total) {
      var rem = Math.max(0, R.deadline - now);
      drawClock(rem / R.total, Math.ceil(rem / 1000));
      if (rem <= 0) { timeUp(); return; }
    }
    R.raf = requestAnimationFrame(loop);
  }

  function drawClock(frac, secs) {
    var lit = Math.max(0, Math.ceil(frac * BLOCKS - 1e-9));
    if (lit !== R.lit) {
      R.lit = lit;
      for (var k = 0; k < BLOCKS; k++) RING[k].classList.toggle("off", k < BLOCKS - lit);
    }
    if (secs !== R.secs) {
      R.secs = secs;
      $("clock-num").innerHTML = pixel(String(secs), { scale: 3 });
      setClock(secs <= 5 ? "c-low" : frac <= 0.5 ? "c-mid" : "c-ok", "SECONDS LEFT");
      if (secs <= 5 && secs > 0) Sound.tick();
    }
  }

  function setFeedback(html, cls) {
    var f = $("feedback");
    f.innerHTML = html;
    f.className = "feedback" + (cls ? " " + cls : "");
  }

  function shake() {
    var f = $("answer-form");
    f.classList.remove("shake");
    void f.offsetWidth;
    f.classList.add("shake");
  }

  /* Name lookup across every answer in the bank, to tell "that's real but not on this table"
   * apart from "that's not a thing". Several things can share a name (Titanoboa the sea
   * creature and Titanoboa the shard), so each name keeps all of them. */
  var GIDX = null, GTYPED = null;
  function gidx() {
    if (!GIDX) {
      GIDX = {};
      GTYPED = M.typeWordSet(BANK.generic);
      E.forEach(function (e, i) {
        [e[0]].concat(e[3] || []).forEach(function (n) {
          var k = M.key(n);
          if (!k) return;
          var l = GIDX[k] || (GIDX[k] = []);
          if (l.indexOf(i) < 0) l.push(i);
        });
      });
    }
    return GIDX;
  }
  /* The typed words as they stand, or with their synonyms: an entity index, or -1. */
  function exactLookup(text) {
    var ix = gidx(), k = M.key(text);
    if (!k) return -1;
    var keys = [k].concat(M.synonymForms(k));
    for (var a = 0; a < keys.length; a++) if (ix.hasOwnProperty(keys[a])) return ix[keys[a]][0];
    return -1;
  }
  /* Also with the word for what it is: "titanoboa shard" is real even on a table without it. */
  function globalLookup(text) {
    var i = exactLookup(text);
    if (i >= 0) return i;
    var ix = gidx(), k = M.key(text), keys = [k].concat(M.synonymForms(k));
    for (var a = 0; a < keys.length; a++) {
      var trims = M.typeTrims(keys[a], GTYPED);
      for (var b = 0; b < trims.length; b++) {
        var l = ix.hasOwnProperty(trims[b].k) ? ix[trims[b].k] : [];
        for (var c = 0; c < l.length; c++) {
          var kind = kindLabel(E[l[c]]);
          if (trims[b].cut.every(function (w) { return M.typeFits(w, kind); })) return l[c];
        }
      }
    }
    return -1;
  }

  function submit(ev) {
    if (ev) ev.preventDefault();
    if (!R || R.phase === "done") return;
    Sound.unlock();
    var input = $("answer"), val = input.value.trim();
    if (!val) { shake(); return; }
    if (!R.ix) R.ix = buildIx(R.q);

    if (R.pending) {
      var kv = M.key(val);
      if (kv === M.key(R.pending.input) || kv === M.key(R.pending.name)) { accept(R.pending.index, val); return; }
    }
    var m = M.match(R.ix, val);
    // A suggestion never swaps one real thing for another: "midas staff" is not Midas' Sword
    // just because both are Midas-something.
    if (m.kind === "suggest" && (m.via === "type" || m.via === "typo" || m.via === "extra") && exactLookup(val) >= 0) m = { kind: "none" };
    if (m.kind === "exact") { accept(m.index, val); return; }
    if (m.kind === "suggest") {
      var name = ansName(R.q, m.index);
      R.pending = { input: val, index: m.index, name: name };
      setFeedback('<button type="button" class="sugg" id="sugg-btn"><span class="typed">“' + esc(val) + '”</span> → <b>' + esc(name) +
        '</b></button><span class="sub">submit again to confirm · or edit</span>', "suggest");
      Sound.hint();
      return;
    }
    R.pending = null;
    if (m.kind === "ambiguous") {
      // "gillsplash" with a Gillsplash Belt and a Gillsplash Cloak on the table: say which
      var opts = m.options.slice(0, 3).map(function (i) { return ansName(R.q, i); }), more = m.options.length - opts.length;
      setFeedback('<span class="typed">“' + esc(val) + '”</span>: which one? ' + esc(opts.join(" · ")) +
        (more > 0 ? " · +" + more + " more" : "") + '<span class="sub">add a word to pick one</span>', "suggest");
      Sound.hint();
      input.select();
      return;
    }
    var known = globalLookup(val) >= 0;
    setFeedback('<span class="typed">“' + esc(val) + '”</span>: ' + (known ? "real, but not on this loot table" : "no drop") + ". try again", "bad");
    Sound.bad();
    shake();
    input.select();
  }

  function onType() {
    if (!R || R.phase === "done") return;
    var f = $("feedback");
    if (R.pending && M.key($("answer").value) !== M.key(R.pending.input)) {
      R.pending = null;
      setFeedback("", "");
    } else if (f.classList.contains("bad")) {
      f.classList.add("stale");
    }
  }

  function accept(idx, typed) {
    var a = R.q.a[idx];
    finishPrompt({ a: idx, t: a[1], p: TIERS[a[1]].pts, w: typed, n: E[a[0]][0] });
  }

  function timeUp() { finishPrompt({ a: -1, t: -1, p: 0, w: $("answer").value.trim(), why: "time" }); }
  function giveUp() {
    if (!R || R.phase === "done") return;
    finishPrompt({ a: -1, t: -1, p: 0, w: "", why: "skip" });
  }

  function finishPrompt(rec) {
    if (!R || R.phase === "done") return;
    R.phase = "done";
    cancelAnimationFrame(R.raf);
    var why = rec.why;
    delete rec.why;
    G.ans[R.i] = rec;
    G.ans.length = R.i + 1;
    save();
    renderPips();
    renderRunningScore();
    reveal(rec, why);
  }

  /* --------------------------------------------------------------- reveal */

  /* Split a fact like "LEGENDARY SWORD · +350 Intelligence · Requires Floor VII completion" into
   * the rarity (colours the name), the type ("Sword", shown under the name) and the other lines. */
  function factParts(fact, kind) {
    var segs = String(fact || "").split(" · ").filter(Boolean), rarity = null, type = "", lines = [];
    function nice(t) {
      t = t.trim();
      if (!t || t === "NONE") return "";
      if (t === t.toUpperCase()) t = t.toLowerCase();
      return t.charAt(0).toUpperCase() + t.slice(1);
    }
    segs.forEach(function (s, i) {
      var m = RARITY_RE.exec(s);
      if (m && !rarity && (i === 0 || s === s.toUpperCase())) {
        // "LEGENDARY SWORD", or a lead like "EPIC Forest shard" / "RARE armor set"
        rarity = { text: s, cls: RARITY_CLS[m[1]] };
        if (!type) type = nice(s.slice(m[0].length));
      } else if (i === 0 && !type && s === s.toUpperCase() && /^[A-Z][A-Z ]+$/.test(s) && s.split(" ").length <= 3) {
        type = s === String(kind).toUpperCase() ? kind : nice(s);   // a common item: just "ACCESSORY"
      } else lines.push(s);
    });
    return { rarity: rarity, type: type || kind, lines: lines };
  }

  function crowdLine(q, share, salt, mine) {
    var total = S.crowd(q.id, salt), n = S.chose(share, total);
    if (mine && n === 0) return "<b>Nobody else</b> said this. Out of " + fmt(total) + " players, only you.";
    return "<b>" + fmt(n) + "</b> of " + fmt(total) + " players said this (" + pct(share) + ")";
  }

  function reveal(rec, why) {
    var q = R.q, tier = tierOf(rec.t), card = $("reveal-card"), html = "";
    $("ask").hidden = true;
    var rv = $("reveal");
    rv.hidden = false;
    rv.className = "reveal " + (rec.t >= 0 ? "t" + rec.t : "miss");
    $("reveal-banner").innerHTML = pixel(tier.name, { scale: 3, cls: "tier", rainbow: rec.t === 5 });

    if (rec.a >= 0) {
      var a = q.a[rec.a], e = E[a[0]], parts = factParts(e[1], kindLabel(e)), kind = parts.type;
      html += '<div class="tt-name ' + (parts.rarity ? parts.rarity.cls : "r-plain") + '">' + esc(e[0]) + "</div>";
      if (kind) html += '<div class="tt-kind">' + esc(kind) + "</div>";
      if (parts.lines.length) {
        html += '<div class="tt-gap"></div>';
        parts.lines.forEach(function (l) { html += '<div class="tt-line">' + esc(l) + "</div>"; });
      }
      html += '<div class="tt-gap"></div>';
      html += '<div class="tt-crowd">' + crowdLine(q, a[2], G.salt, true) + "</div>";
      html += '<div class="tt-pts">+' + tier.pts + " pts <span>(+" + coins(tier.pts) + " coins)</span></div>";
      html += '<div class="tt-blurb">' + esc(tier.blurb) + "</div>";
      html += '<div class="tt-gap"></div>';
      html += '<div class="tt-rarity tier-t' + rec.t + '">' + esc(tier.short + " " + (kind || "drop").toUpperCase()) + "</div>";
      Sound.reveal(rec.t);
      if (rec.t === 5) burst($("reveal-banner"), 34);
    } else {
      html += '<div class="tt-name r-plain">' + (why === "skip" ? "Skipped" : "Time's up!") + "</div>";
      if (rec.w) html += '<div class="tt-kind">Last thing typed: “' + esc(rec.w) + "”</div>";
      html += '<div class="tt-gap"></div><div class="tt-line">Drops you could have had:</div>';
      sampleDrops(q).forEach(function (i) {
        var x = q.a[i];
        html += '<div class="tt-line">' + chip(x[1]) + " " + esc(E[x[0]][0]) + "</div>";
      });
      html += '<div class="tt-gap"></div><div class="tt-pts dim">+0 pts</div>';
      Sound.miss();
    }
    card.innerHTML = html;

    var top = q.a[0], extra = [];
    extra.push(plural(q.a.length, "drop") + " on this loot table");
    if (rec.a !== 0) extra.push("most common: <b>" + esc(E[top[0]][0]) + "</b> (" + pct(top[2]) + ")");
    else extra.push("you found the most common one");
    $("reveal-extra").innerHTML = extra.join(" · ");

    var last = G.ans.length >= G.qs.length;
    var nb = $("next-btn");
    nb.textContent = last ? "SEE RESULTS ▸" : "NEXT PROMPT ▸";
    R.revealedAt = Date.now();
    rv.classList.remove("pop");
    void rv.offsetWidth;
    rv.classList.add("pop");
    setTimeout(function () {
      try { nb.focus({ preventScroll: true }); } catch (e) { nb.focus(); }
      var r = rv.getBoundingClientRect();
      if (r.bottom > window.innerHeight) rv.scrollIntoView({ behavior: reducedMotion() ? "auto" : "smooth", block: "nearest" });
    }, 60);
  }

  /* a common answer, something mid-table and the RNGesus pick */
  function sampleDrops(q) {
    var out = [0], mid = -1, rng = -1;
    q.a.forEach(function (a, i) {
      if (a[1] === 5) rng = i;
      else if (mid < 0 && (a[1] === 2 || a[1] === 3)) mid = i;
    });
    if (mid > 0) out.push(mid);
    if (rng > 0) out.push(rng);
    return out;
  }

  function chip(t) {
    var x = tierOf(t);
    return '<span class="chip ' + (t >= 0 ? "t" + t : "miss") + '">' + esc(x.short) + "</span>";
  }

  function burst(host, n) {
    if (reducedMotion()) return;
    for (var i = 0; i < n; i++) {
      var s = document.createElement("i");
      s.className = "spark";
      var ang = Math.random() * Math.PI * 2, dist = 50 + Math.random() * 110;
      s.style.setProperty("--dx", (Math.cos(ang) * dist).toFixed(0) + "px");
      s.style.setProperty("--dy", (Math.sin(ang) * dist * 0.7 - 20).toFixed(0) + "px");
      s.style.background = RAINBOW[i % (RAINBOW.length - 1)];
      s.style.animationDelay = (Math.random() * 0.15).toFixed(2) + "s";
      host.appendChild(s);
      setTimeout(s.remove.bind(s), 1500);
    }
  }

  function next() {
    if (!R || R.phase !== "done" || Date.now() - (R.revealedAt || 0) < 350) return;
    if (G.ans.length >= G.qs.length) finish();
    else showPrompt(G.ans.length);
  }

  /* --------------------------------------------------------------- finish */

  function finish() {
    if (!G) return;
    var first = !G.done;
    G.done = true;
    save();
    if (first && !G.logged) {
      G.logged = true;
      var hist = store.get("hist", []);
      hist.push({
        d: G.mode === "daily" ? G.date : today(),
        m: G.mode === "pack" ? "pack:" + G.pack : G.mode,
        s: score(G),
        t: G.ans.map(function (a) { return a.t; })
      });
      if (hist.length > 1500) hist = hist.slice(-1500);
      store.set("hist", hist);
    }
    showResults(first);
  }

  /* -------------------------------------------------------------- results */

  function fieldFor(g) {
    var seed = g.mode === "daily" ? "field|" + g.date : "field|" + g.ids.join(",");
    return S.field(g.qs, seed, 4000);
  }

  function shareText(g, sc, p) {
    var head = g.mode === "daily" ? "Rare Drop #" + dayNumber(g.date) :
      g.mode === "pack" ? "Rare Drop · " + (PACK[g.pack] ? PACK[g.pack].name : "Pack") : "Rare Drop · Unlimited";
    var row = g.ans.map(function (a) { return tierOf(a.t).emoji; }).join("");
    return head + " — " + sc + "/" + MAXPTS + "\n" + row + "\n" + bandOf(sc).name + " · better than " + p + "% of players";
  }

  function showResults(animate) {
    stopPrompt();
    R = null;
    var g = G, sc = score(g), band = bandOf(sc);
    show("results");

    var label = g.mode === "daily" ? "DAILY DROP #" + dayNumber(g.date) + " · " + prettyDate(g.date).toUpperCase() :
      g.mode === "pack" ? "PACK · " + (PACK[g.pack] ? PACK[g.pack].name.toUpperCase() : "") : "UNLIMITED RUN";
    $("res-mode").textContent = label;

    var scoreEl = $("res-score");
    if (animate && !reducedMotion()) countUp(sc, 900, function (v) { scoreEl.innerHTML = pixel(String(v), { scale: 8, cls: "score-px" }); });
    else scoreEl.innerHTML = pixel(String(sc), { scale: 8, cls: "score-px" });
    $("res-max").textContent = "/ " + MAXPTS;
    var bandEl = $("res-band");
    bandEl.textContent = band.name;
    bandEl.className = "res-band " + band.cls;
    $("res-coins").textContent = "+" + coins(sc) + " coins";
    $("res-emoji").textContent = g.ans.map(function (a) { return tierOf(a.t).emoji; }).join("");

    var field = fieldFor(g), p = S.percentile(field, sc);
    $("res-curve").innerHTML = curveSVG(field, sc);
    $("res-pct").innerHTML = "BETTER THAN <b>" + p + "%</b> OF " + (g.mode === "daily" ? "TODAY'S PLAYERS" : "PLAYERS ON THESE PROMPTS");
    G.pctile = p;

    renderLog(g);
    renderBands(sc);
    renderLoot(g);

    var again = $("res-again");
    again.textContent = g.mode === "pack" ? "ANOTHER " + (PACK[g.pack] ? PACK[g.pack].name.toUpperCase() : "PACK") + " RUN ▸" :
      g.mode === "daily" ? "KEEP GRINDING ▸" : "NEXT RUN ▸";
    renderFoot(g);
    updateCountdowns();
  }

  function countUp(to, ms, render) {
    var t0 = performance.now();
    (function f(now) {
      var k = Math.min(1, (now - t0) / ms);
      render(Math.round(to * (1 - Math.pow(1 - k, 3))));
      if (k < 1) requestAnimationFrame(f);
    })(t0);
  }

  function curveSVG(scores, me) {
    var n = scores.length, hi = scores[Math.min(n - 1, Math.floor(n * 0.997))];
    var xmax = Math.min(MAXPTS, Math.max(250, Math.ceil(Math.max(hi, me + 30) / 50) * 50));
    var dens = S.density(scores, xmax, 80);
    var W = 340, H = 140, L = 12, Rt = 12, T = 30, B = 22;
    var ymax = 0;
    dens.forEach(function (d) { if (d.y > ymax) ymax = d.y; });
    ymax = ymax || 1;
    function X(v) { return L + (W - L - Rt) * Math.min(v, xmax) / xmax; }
    function Y(v) { return H - B - (H - B - T) * v / ymax; }
    var line = dens.map(function (d, i) { return (i ? "L" : "M") + X(d.x).toFixed(1) + " " + Y(d.y).toFixed(1); }).join("");
    var area = line + "L" + X(xmax).toFixed(1) + " " + (H - B) + "L" + X(0).toFixed(1) + " " + (H - B) + "Z";
    var mx = X(me), id = "beat" + (++pxSeq);
    var step = xmax <= 300 ? 50 : 100, ticks = "";
    for (var v = 0; v <= xmax; v += step) {
      ticks += '<line class="c-tick" x1="' + X(v).toFixed(1) + '" x2="' + X(v).toFixed(1) + '" y1="' + (H - B) + '" y2="' + (H - B + 4) + '"/>' +
        '<text class="c-lbl" x="' + X(v).toFixed(1) + '" y="' + (H - 6) + '">' + v + "</text>";
    }
    var lab = "YOU · " + me, lw = lab.length * 6.6 + 12;
    var lx = Math.max(2, Math.min(W - lw - 2, mx - lw / 2));
    return '<svg class="curve" viewBox="0 0 ' + W + " " + H + '" role="img" aria-label="Score distribution with your score marked">' +
      '<defs><clipPath id="' + id + '"><rect x="0" y="0" width="' + mx.toFixed(1) + '" height="' + H + '"/></clipPath></defs>' +
      '<path class="c-area" d="' + area + '"/>' +
      '<path class="c-beat" d="' + area + '" clip-path="url(#' + id + ')"/>' +
      '<path class="c-line" d="' + line + '"/>' +
      '<line class="c-axis" x1="' + L + '" x2="' + (W - Rt) + '" y1="' + (H - B) + '" y2="' + (H - B) + '"/>' + ticks +
      '<line class="c-you" x1="' + mx.toFixed(1) + '" x2="' + mx.toFixed(1) + '" y1="' + (T - 6) + '" y2="' + (H - B) + '"/>' +
      '<rect class="c-tag" x="' + lx.toFixed(1) + '" y="4" width="' + lw.toFixed(1) + '" height="18"/>' +
      '<text class="c-tagtxt" x="' + (lx + lw / 2).toFixed(1) + '" y="17">' + lab + "</text></svg>";
  }

  function renderLog(g) {
    var html = "";
    g.qs.forEach(function (q, i) {
      var a = g.ans[i] || { a: -1, t: -1, p: 0 }, cls = a.t >= 0 ? "t" + a.t : "miss";
      var name = a.a >= 0 ? esc(ansName(q, a.a)) : '<span class="dim">no drop</span>';
      html += '<li class="log-row ' + cls + '">' +
        '<div class="log-q"><span class="log-n">' + (i + 1) + "</span>" + esc(q.p) + "</div>" +
        '<div class="log-a">' + chip(a.t) + ' <span class="log-name">' + name + "</span></div>" +
        '<div class="lolli ' + cls + '"><span class="stick" style="width:' + a.p + '%"></span><span class="dot" style="left:' + a.p + '%"></span></div>' +
        '<div class="log-p ' + cls + '">' + a.p + "</div></li>";
    });
    $("res-log").innerHTML = html;
  }

  function renderBands(sc) {
    var me = bandOf(sc);
    $("res-bands").innerHTML = BANDS.map(function (b) {
      return '<li class="band' + (b === me ? " me" : "") + '"><span class="band-r">' + b.min + (b.max >= MAXPTS ? "+" : "–" + b.max) +
        '</span><span class="band-n ' + b.cls + '">' + esc(b.name) + "</span>" + (b === me ? '<span class="band-you">◀ you</span>' : "") + "</li>";
    }).join("");
  }

  function renderLoot(g) {
    var host = $("res-loot");
    host.innerHTML = "";
    g.qs.forEach(function (q, i) {
      var rec = g.ans[i] || { a: -1, t: -1 };
      var d = document.createElement("details");
      d.className = "loot-q";
      var s = document.createElement("summary");
      s.innerHTML = '<span class="lq-n">' + (i + 1) + '</span><span class="lq-p">' + esc(q.p) +
        '<span class="lq-you">' + (rec.a >= 0 ? "you: " + esc(ansName(q, rec.a)) : "no drop") + "</span></span>" + chip(rec.t);
      d.appendChild(s);
      var body = document.createElement("div");
      body.className = "loot-body";
      d.appendChild(body);
      d.addEventListener("toggle", function () {
        if (d.open && !body.firstChild) buildLootBody(body, q, rec, g.salt);
      });
      host.appendChild(d);
    });
  }

  function buildLootBody(body, q, rec, salt) {
    var total = S.crowd(q.id, salt), LIMIT = 40, expanded = false;
    var rows = q.a.map(function (a, i) {
      var e = E[a[0]];
      return { i: i, e: e, t: a[1], s: a[2], k: " " + M.norm(e[0] + " | " + (e[3] || []).join(" | ")) };
    });
    var rng = rows.filter(function (r) { return r.t === 5; })[0];

    var head = document.createElement("div");
    head.className = "loot-head";
    head.innerHTML = "<span>" + plural(rows.length, "drop") + " · " + fmt(total) + " players · " + pct(q.m * 1e6) + " drew a blank</span>";
    body.appendChild(head);

    if (rng) {
      var feat = document.createElement("div");
      feat.className = "loot-rng" + (rec.a === rng.i ? " you" : "");
      feat.innerHTML = '<div class="lr-top">' + chip(5) + ' <b class="rbw-text">' + esc(rng.e[0]) + "</b>" +
        (rec.a === rng.i ? ' <span class="lr-you">you!</span>' : "") + "</div>" +
        '<div class="lr-fact">' + esc(rng.e[1] || kindLabel(rng.e)) + "</div>" +
        '<div class="lr-crowd">' + crowdLine(q, rng.s, salt, rec.a === rng.i) + "</div>";
      body.appendChild(feat);
    }

    var search = document.createElement("input");
    search.type = "search";
    search.className = "loot-search";
    search.placeholder = "Search " + plural(rows.length, "drop") + "…";
    search.setAttribute("aria-label", "Search this loot table");
    body.appendChild(search);

    var list = document.createElement("ol");
    list.className = "loot-list";
    body.appendChild(list);

    var more = document.createElement("button");
    more.type = "button";
    more.className = "btn small more";
    more.textContent = "SHOW ALL " + rows.length;
    body.appendChild(more);

    function rowHTML(r) {
      var n = S.chose(r.s, total), you = rec.a === r.i;
      return '<li class="lr' + (you ? " you" : "") + '" title="' + esc(r.e[1] || "") + '">' + chip(r.t) +
        '<span class="lr-name">' + esc(r.e[0]) + (you ? ' <span class="lr-you">you</span>' : "") + "</span>" +
        '<span class="lr-n">' + (n ? fmt(n) : "–") + '</span><span class="lr-p">' + pct(r.s) + "</span></li>";
    }
    function draw() {
      var f = M.norm(search.value), out = [], lim = expanded || f ? Infinity : LIMIT;
      for (var j = 0; j < rows.length && out.length < lim; j++) {
        if (f && rows[j].k.indexOf(" " + f) < 0 && rows[j].k.indexOf(f) < 0) continue;
        out.push(rowHTML(rows[j]));
      }
      list.innerHTML = out.join("") || '<li class="lr empty">No drop on this table matches “' + esc(search.value) + "”.</li>";
      more.hidden = expanded || !!f || rows.length <= LIMIT;
    }
    search.addEventListener("input", draw);
    more.addEventListener("click", function () { expanded = true; draw(); });
    draw();
  }

  function renderFoot(g) {
    var st = statsSummary();
    var bits = [plural(st.games, "game") + " played", "avg " + st.avg, "best " + st.best];
    if (st.streak) bits.push("🔥 " + st.streak + "-day streak");
    $("res-foot").innerHTML = '<p class="foot-stats">' + bits.join(" · ") + "</p>" +
      '<p class="foot-next">Next daily drop in <span class="js-countdown">' + hms(untilMidnight()) + "</span></p>";
  }

  /* ----------------------------------------------------------------- stats */

  function streaks() {
    var all = store.get("daily", {}), keys = Object.keys(all).filter(function (k) { return all[k] && all[k].done; }).sort();
    var best = 0, run = 0;
    keys.forEach(function (k, i) {
      run = i && addDays(keys[i - 1], 1) === k ? run + 1 : 1;
      if (run > best) best = run;
    });
    var cur = 0, d = today();
    if (!(all[d] && all[d].done)) d = addDays(d, -1);
    while (all[d] && all[d].done) { cur++; d = addDays(d, -1); }
    return { cur: cur, best: best, days: keys.length };
  }

  function statsSummary() {
    var hist = store.get("hist", []), tot = 0, best = 0, tiers = [0, 0, 0, 0, 0, 0], miss = 0;
    hist.forEach(function (h) {
      tot += h.s;
      if (h.s > best) best = h.s;
      (h.t || []).forEach(function (t) { if (t >= 0 && t < 6) tiers[t]++; else miss++; });
    });
    var sk = streaks();
    return {
      games: hist.length, avg: hist.length ? Math.round(tot / hist.length) : 0, best: best,
      tiers: tiers, miss: miss, streak: sk.cur, bestStreak: sk.best, days: sk.days, hist: hist
    };
  }

  function renderStats() {
    var st = statsSummary(), seen = Object.keys(seenMap()).length;
    var html = '<div class="stat-grid">' +
      statBox(st.games, "games") + statBox(st.avg, "avg score") + statBox(st.best, "best") +
      statBox(st.tiers[5], "RNGesus drops") + statBox(st.streak, "day streak") + statBox(st.bestStreak, "best streak") +
      "</div>";

    var totalA = st.miss + st.tiers.reduce(function (s, x) { return s + x; }, 0) || 1;
    html += '<h4 class="sec-mini">YOUR DROPS</h4><div class="dist">';
    var rows = TIERS.map(function (t, i) { return { name: t.short, n: st.tiers[i], cls: "t" + i }; }).reverse();
    rows.push({ name: "MISS", n: st.miss, cls: "miss" });
    var maxN = Math.max.apply(null, rows.map(function (r) { return r.n; })) || 1;
    rows.forEach(function (r) {
      html += '<div class="dist-row"><span class="dist-l">' + r.name + '</span><span class="dist-bar"><span class="fill ' + r.cls +
        '" style="width:' + Math.max(r.n ? 3 : 0, Math.round(100 * r.n / maxN)) + '%"></span></span><span class="dist-n">' +
        r.n + ' <small>' + Math.round(100 * r.n / totalA) + "%</small></span></div>";
    });
    html += "</div>";

    var recent = st.hist.slice(-24);
    if (recent.length) {
      html += '<h4 class="sec-mini">' + (recent.length === 1 ? "LAST RUN" : "LAST " + recent.length + " RUNS") + '</h4><div class="spark-bars">';
      recent.forEach(function (h) {
        html += '<span class="sb ' + bandOf(h.s).cls + '" style="height:' + Math.max(4, Math.round(100 * h.s / 500)) + '%" title="' +
          esc(h.d + " · " + (h.m.indexOf("pack:") === 0 ? (PACK[h.m.slice(5)] || { name: "pack" }).name : h.m === "unl" ? "unlimited" : h.m) + " · " + h.s) + '"></span>';
      });
      html += "</div>";
    }
    html += '<p class="stat-note">' + fmt(seen) + " of " + fmt(Q.length) + " prompts seen. Unlimited runs skip prompts you've already played until you've seen them all.</p>";
    $("stats-body").innerHTML = html;
  }

  function statBox(n, label) {
    return '<div class="stat"><div class="stat-n">' + pixel(String(n), { scale: 3 }) + '</div><div class="stat-l">' + label + "</div></div>";
  }

  /* ------------------------------------------------------------------ home */

  function renderHome() {
    var k = today(), all = store.get("daily", {}), rec = all[k], sk = streaks();
    $("daily-title").innerHTML = pixel("DAILY DROP #" + dayNumber(k), { scale: 3 });
    $("daily-date").textContent = prettyDate(k);
    var body = "", btn = $("daily-btn"), foot = "";
    if (rec && rec.done) {
      var sc = rec.score != null ? rec.score : (rec.ans || []).reduce(function (s, a) { return s + (a.p || 0); }, 0);
      var b = bandOf(sc);
      body = '<p>You scored <b class="big-n">' + sc + '</b> · <span class="' + b.cls + '">' + esc(b.name) + "</span></p>" +
        '<p class="emoji-row">' + (rec.ans || []).map(function (a) { return tierOf(a.t).emoji; }).join("") + "</p>";
      btn.textContent = "SEE TODAY'S LOOT";
      foot = 'Next daily drop in <span class="js-countdown">' + hms(untilMidnight()) + "</span>";
    } else if (rec && rec.ans && rec.ans.length) {
      body = "<p>You're partway through today's drop.</p>";
      btn.textContent = "RESUME (" + rec.ans.length + "/" + PER + ") ▸";
    } else {
      body = "<p>Seven prompts, the same for everyone today. The rarer your answer, the bigger the drop.</p>";
      btn.textContent = "PLAY TODAY'S DROP ▸";
    }
    if (sk.cur) foot = (foot ? foot + " · " : "") + "🔥 " + sk.cur + "-day streak";
    $("daily-body").innerHTML = body;
    $("daily-foot").innerHTML = foot;

    var seen = seenMap(), nSeen = Q.filter(function (q) { return seen[q.id]; }).length;
    var run = store.get("run", null);
    var live = run && run.ids && run.ans && run.ans.length < run.ids.length && run.ans.length > 0;
    $("unl-title").innerHTML = pixel("UNLIMITED", { scale: 3 });
    $("unl-body").innerHTML = "<p>Fresh prompts every run, no repeats until you've seen all " + fmt(Q.length) + ".</p>" +
      '<div class="meter"><span style="width:' + (100 * nSeen / Q.length).toFixed(1) + '%"></span></div>' +
      '<p class="meter-l">' + fmt(nSeen) + " / " + fmt(Q.length) + " prompts seen · difficulty: " + settings.pool + "</p>";
    var ub = $("unl-btn"), un = $("unl-new");
    if (live) {
      var lbl = run.mode === "pack" && PACK[run.pack] ? PACK[run.pack].name + " pack" : "run";
      ub.textContent = "RESUME " + lbl.toUpperCase() + " (" + run.ans.length + "/" + run.ids.length + ") ▸";
      un.hidden = false;
    } else {
      ub.textContent = "START A RUN ▸";
      un.hidden = true;
    }

    $("packs-title").innerHTML = pixel("TOPIC PACKS", { scale: 3 });
    $("packs").innerHTML = PACKS.map(function (p) {
      var s = p.pool.filter(function (q) { return seen[q.id]; }).length;
      return '<button type="button" class="pack" data-pack="' + p.k + '"><span class="pack-n">' + esc(p.name) + '</span><span class="pack-c">' +
        p.pool.length + ' prompts</span><span class="pack-m"><span style="width:' + (100 * s / p.pool.length).toFixed(1) + '%"></span></span></button>';
    }).join("");
    updateCountdowns();
  }

  function updateCountdowns() {
    var els = document.querySelectorAll(".js-countdown"), t = hms(untilMidnight());
    for (var i = 0; i < els.length; i++) els[i].textContent = t;
  }

  /* --------------------------------------------------------------- dialogs */

  function openDialog(id) {
    var d = $(id);
    if (id === "dlg-stats") renderStats();
    if (id === "dlg-settings") syncSettings();
    if (typeof d.showModal === "function") { if (!d.open) d.showModal(); }
    else d.setAttribute("open", "");
  }

  function closeDialog(d) {
    if (typeof d.close === "function") d.close();
    else d.removeAttribute("open");
    if (view === "play" && R && R.phase !== "done") $("answer").focus();
  }

  function syncSettings() {
    var f = $("settings-form");
    f.querySelectorAll('input[name="timer"]').forEach(function (r) { r.checked = +r.value === settings.timer; });
    f.querySelectorAll('input[name="pool"]').forEach(function (r) { r.checked = r.value === settings.pool; });
    $("set-sound").checked = !!settings.sound;
    var rs = $("reset-all");
    rs.textContent = "RESET EVERYTHING";
    rs.classList.remove("armed");
  }

  function renderHelp() {
    var rows = TIERS.map(function (t, i) {
      return "<tr><td>" + chip(i) + "</td><td>" + t.pts + "</td><td>" + esc(t.blurb) + "</td><td>" + t.emoji + "</td></tr>";
    }).join("") + "<tr><td>" + chip(-1) + "</td><td>0</td><td>Time ran out, or you skipped.</td><td>⬛</td></tr>";
    $("help-tiers").innerHTML = rows;
    $("help-bands").innerHTML = BANDS.map(function (b) {
      return '<li><b>' + b.min + (b.max >= MAXPTS ? "+" : "–" + b.max) + '</b> <span class="' + b.cls + '">' + esc(b.name) + "</span></li>";
    }).join("");
    $("help-count").textContent = fmt(Q.length) + " prompts · " + fmt(E.length) + " different answers";
  }

  /* ----------------------------------------------------------------- wiring */

  function init() {
    buildRing();
    $("logo").innerHTML = pixel("RARE DROP!", { scale: 4, cls: "logo-px" });
    $("btn-help").innerHTML = icon("help", { scale: 3 });
    $("btn-stats").innerHTML = icon("stats", { scale: 3 });
    $("btn-settings").innerHTML = icon("gear", { scale: 3 });
    document.querySelectorAll(".dlg-x").forEach(function (b) { b.innerHTML = icon("close", { scale: 3 }); });
    renderHelp();

    $("logo").addEventListener("click", goHome);
    $("btn-help").addEventListener("click", function () { openDialog("dlg-help"); });
    $("btn-stats").addEventListener("click", function () { openDialog("dlg-stats"); });
    $("btn-settings").addEventListener("click", function () { openDialog("dlg-settings"); });

    document.querySelectorAll("dialog").forEach(function (d) {
      d.addEventListener("click", function (e) { if (e.target === d) closeDialog(d); });
      d.addEventListener("close", function () { if (view === "play" && R && R.phase !== "done") $("answer").focus(); });
    });
    document.querySelectorAll(".dlg-x").forEach(function (b) {
      b.addEventListener("click", function () { closeDialog(b.closest("dialog")); });
    });

    $("daily-btn").addEventListener("click", startDaily);
    $("unl-btn").addEventListener("click", function () {
      var run = store.get("run", null);
      if (run && run.ids && run.ans && run.ans.length > 0 && run.ans.length < run.ids.length) resumeRun();
      else startRun(null);
    });
    $("unl-new").addEventListener("click", function () { startRun(null); });
    $("packs").addEventListener("click", function (e) {
      var b = e.target.closest(".pack");
      if (b) startRun(b.getAttribute("data-pack"));
    });

    $("answer-form").addEventListener("submit", submit);
    $("answer").addEventListener("input", onType);
    $("feedback").addEventListener("click", function (e) {
      if (e.target.closest("#sugg-btn") && R && R.pending) accept(R.pending.index, $("answer").value.trim());
    });
    $("give-up").addEventListener("click", giveUp);
    $("next-btn").addEventListener("click", next);
    document.addEventListener("keydown", function (e) {
      if (e.key !== "Enter" || view !== "play" || !R || R.phase !== "done") return;
      if (e.target && (e.target.tagName === "BUTTON" || e.target.tagName === "INPUT")) return;
      if (document.querySelector("dialog[open]")) return;
      e.preventDefault();
      next();
    });

    $("res-copy").addEventListener("click", function () {
      if (G) copy(shareText(G, score(G), G.pctile || 0));
    });
    $("res-again").addEventListener("click", function () {
      if (G && G.mode === "pack" && PACK[G.pack]) startRun(G.pack);
      else startRun(null);
    });
    $("res-home").addEventListener("click", goHome);

    var sf = $("settings-form");
    sf.addEventListener("change", function (e) {
      var t = e.target;
      if (t.name === "timer") settings.timer = +t.value;
      if (t.name === "pool") settings.pool = t.value;
      if (t.id === "set-sound") { settings.sound = t.checked; if (t.checked) { Sound.unlock(); Sound.hint(); } }
      saveSettings();
      if (view === "home") renderHome();
      if (t.name === "timer" && view === "play" && R && R.phase !== "done") toast("New timer starts with the next prompt.");
    });
    sf.addEventListener("submit", function (e) { e.preventDefault(); });
    $("reset-seen").addEventListener("click", function () {
      store.del("seen");
      toast("Seen prompts cleared. Unlimited can pick any prompt again.");
      if (view === "home") renderHome();
    });
    $("reset-all").addEventListener("click", function () {
      var b = $("reset-all");
      if (!b.classList.contains("armed")) {
        b.classList.add("armed");
        b.textContent = "CLICK AGAIN TO WIPE ALL STATS";
        return;
      }
      store.wipe();
      location.reload();
    });

    setInterval(updateCountdowns, 1000);
    // the daily rolls over at local midnight
    var shownDay = today();
    setInterval(function () {
      if (today() !== shownDay) { shownDay = today(); if (view === "home") renderHome(); }
    }, 30000);

    setTimeout(function () { globalLookup("warm up"); }, 1200);

    renderHome();
    show("home");
    if (!store.get("welcomed", false)) {
      store.set("welcomed", true);
      openDialog("dlg-help");
    }
  }

  function copy(text) {
    function done() { toast("Result copied. Paste it anywhere!"); }
    function fallback() {
      var ta = document.createElement("textarea");
      ta.value = text;
      ta.setAttribute("readonly", "");
      ta.style.position = "fixed";
      ta.style.opacity = "0";
      document.body.appendChild(ta);
      ta.select();
      var ok = false;
      try { ok = document.execCommand("copy"); } catch (e) { ok = false; }
      ta.remove();
      if (ok) done();
      else toast("Couldn't reach the clipboard here.");
    }
    if (navigator.clipboard && window.isSecureContext) navigator.clipboard.writeText(text).then(done, fallback);
    else fallback();
  }

  // exposed for debugging in the console
  window.RareDrop = {
    bank: BANK,
    state: function () { return { view: view, game: G && plain(G), prompt: R && { i: R.i, id: R.q.id, phase: R.phase } }; },
    match: function (qid, text) { var q = BYID[qid]; return q ? M.match(buildIx(q), text) : null; }
  };

  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", init);
  else init();
})();
