/* Rare Drop — answer matching.
 *
 * norm/sing/key mirror tools/textnorm.py exactly, so answers built by the
 * Python script and words typed by the player normalise the same way.
 *
 * The matcher is deliberately conservative: an exact name or alias is
 * accepted, anything else can at most become a *suggestion* the player has to
 * confirm by submitting again (like a "did you mean"). Random words don't
 * snap onto real answers.
 */
(function (root) {
  "use strict";

  // Little words a name can do without, and the ways they get mistyped: "aspect of teh dragons"
  // is still Aspect of the Dragons. No SkyBlock name uses the typos as words.
  var STOP = { the: 1, of: 1, a: 1, an: 1, and: 1,
    teh: 1, hte: 1, th: 1, thw: 1, tge: 1, rhe: 1, yhe: 1, tje: 1, thhe: 1, tthe: 1,
    fo: 1, pf: 1, ofthe: 1, ofteh: 1, adn: 1, nad: 1, amd: 1, abd: 1 };
  var IRREG = {
    wolves: "wolf", leaves: "leaf", knives: "knife", elves: "elf", hooves: "hoof", halves: "half",
    thieves: "thief", shelves: "shelf", lives: "life", calves: "calf", loaves: "loaf", scarves: "scarf",
    teeth: "tooth", feet: "foot", geese: "goose", mice: "mouse", fungi: "fungus", cacti: "cactus", shoes: "shoe"
  };

  function clean(s) {
    return String(s == null ? "" : s).replace(/§.|%%[a-z_]+%%/g, "").split(/\s+/).filter(Boolean).join(" ");
  }

  function norm(s) {
    s = clean(s).normalize("NFKD").replace(/[̀-ͯ]/g, "").toLowerCase();
    s = s.replace(/&/g, " and ");
    // "L.A.S.R." -> "lasr", so the dotted letters don't fall apart into stop words
    s = s.replace(/\b(?:[a-z0-9]\.){2,}[a-z0-9]?/g, function (m) { return m.replace(/\./g, ""); });
    s = s.replace(/['’`]/g, "").replace(/[^a-z0-9]+/g, " ");
    return s.split(" ").filter(Boolean).join(" ");
  }

  function endsWithAny(w, list) {
    for (var i = 0; i < list.length; i++) if (w.slice(-list[i].length) === list[i]) return true;
    return false;
  }

  function sing(w) {
    if (IRREG.hasOwnProperty(w)) return IRREG[w];
    if (w.length <= 3) return w;
    if (endsWithAny(w, ["ies"]) && w.length > 4) return w.slice(0, -3) + "y";
    if (endsWithAny(w, ["ches", "shes", "sses"]) || (endsWithAny(w, ["oes"]) && w.length > 4)) return w.slice(0, -2);
    if (endsWithAny(w, ["ie"])) return w.slice(0, -2) + "y";
    if (w.charAt(w.length - 1) === "s" && !endsWithAny(w, ["ss", "us", "is"])) return w.slice(0, -1);
    return w;
  }

  function key(s) {
    var n = norm(s);
    var ws = n.split(" ").filter(function (w) { return w && !STOP[w]; }).map(sing);
    return ws.length ? ws.join(" ") : n;
  }

  function compact(s) { return key(s).replace(/ /g, ""); }

  /* Optimal string alignment distance (Levenshtein + adjacent swaps), with an
   * early exit once the distance can't stay under `max`. */
  function osa(a, b, max) {
    var la = a.length, lb = b.length;
    if (Math.abs(la - lb) > max) return max + 1;
    var prev2 = null, prev = new Array(lb + 1), cur = new Array(lb + 1), i, j;
    for (j = 0; j <= lb; j++) prev[j] = j;
    for (i = 1; i <= la; i++) {
      cur[0] = i;
      var rowMin = cur[0];
      for (j = 1; j <= lb; j++) {
        var cost = a.charCodeAt(i - 1) === b.charCodeAt(j - 1) ? 0 : 1;
        var v = Math.min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + cost);
        if (prev2 && i > 1 && j > 1 && a.charCodeAt(i - 1) === b.charCodeAt(j - 2) && a.charCodeAt(i - 2) === b.charCodeAt(j - 1)) {
          v = Math.min(v, prev2[j - 2] + 1);
        }
        cur[j] = v;
        if (v < rowMin) rowMin = v;
      }
      if (rowMin > max) return max + 1;
      prev2 = prev.slice(); var t = prev; prev = cur; cur = t;
    }
    return prev[lb];
  }

  function allowedEdits(len) {
    if (len <= 4) return 0;   // short names: "jake" is not a typo of "james"
    if (len <= 7) return 1;
    if (len <= 12) return 2;
    return 3;
  }

  var ROMAN_TAIL = /\s+(?:[ivx]+|\d+)$/;

  /* Type words a name can do without, on top of the bank's generic list (belt, minion, armor,
   * helmet...): "gillsplash" is enough for Gillsplash Belt, "red" for Red Gift. */
  var KIND_WORDS = ["blessing", "gift", "present", "shard", "dye", "fragment", "skin", "essence", "vinyl", "chip",
    "rune", "gemstone", "crystal", "powder", "banner", "candy", "mixin", "enrichment", "boost"];

  /* The other way round, a player may add the word for what a thing is to a name that goes
   * without it: "titanoboa shard" is Titanoboa, "scatha pet" Scatha, "jake npc" Jake. These
   * words count on top of the ones above, for typed words only. */
  var TYPED_WORDS = ["item", "perk", "rabbit", "ability", "visitor", "fish", "power", "creature", "monster", "enchant"];

  /* What such a word says the thing is. It has to agree with the answer: "zealot shard" is not
   * the Zealot mob, "megalodon pet" not the sea creature. A word not listed (belt, sword...)
   * fits anything. */
  var WORD_KINDS = {
    shard: ["Shard"], pet: ["Pet"], npc: ["NPC", "Garden visitor"], visitor: ["Garden visitor"],
    mob: ["Mob", "Sea creature"], monster: ["Mob", "Sea creature"], creature: ["Mob", "Sea creature"], boss: ["Mob"],
    minion: ["Minion"], collection: ["Collection"], skill: ["Skill"],
    island: ["Island", "Area"], area: ["Island", "Area"], zone: ["Island", "Area"],
    enchant: ["Enchantment"], enchantment: ["Enchantment"], reforge: ["Reforge"], mayor: ["Mayor"],
    perk: ["Perk"], potion: ["Potion"], rabbit: ["Rabbit"], ability: ["Ability"], power: ["Accessory power"],
    fish: ["Trophy fish", "Sea creature"], item: ["Item", "Armor set"]
  };
  function typeFits(word, kind) {
    var ks = WORD_KINDS.hasOwnProperty(word) ? WORD_KINDS[word] : null;
    return !ks || !kind || ks.indexOf(kind) >= 0;
  }

  /* Two-word ones, read as their last word: "water hydra sea creature" is a Water Hydra. */
  var TYPED_PHRASES = { "sea creature": "creature", "trophy fish": "fish", "garden visitor": "visitor",
    "accessory power": "power", "attribute shard": "shard", "hunting shard": "shard" };

  function typeWordSet(generic) {
    var s = {};
    (generic || []).concat(KIND_WORDS, TYPED_WORDS).forEach(function (g) { s[g] = 1; });
    return s;
  }

  /* The typed words less a type word at one end, or at both: "titanoboa shard" -> "titanoboa",
   * "pet scatha" -> "scatha". Each try says which words it cut. */
  function typeTrims(k, set) {
    var w = k.split(" "), out = [];
    function push(lo, hi) {
      var ws = w.slice(lo, hi);
      if (ws.join("").length < 3 || ws.every(function (x) { return set[x]; })) return;
      out.push({ k: ws.join(" "), cut: w.slice(0, lo).concat(w.slice(hi)) });
    }
    if (w.length < 2) return out;
    var first = !!set[w[0]], last = !!set[w[w.length - 1]];
    var tail = w.length > 2 && TYPED_PHRASES[w[w.length - 2] + " " + w[w.length - 1]];
    if (tail) {
      var ws = w.slice(0, -2);
      if (ws.join("").length >= 3) out.push({ k: ws.join(" "), cut: [tail] });
    }
    if (last) push(0, w.length - 1);
    if (first) push(1, w.length);
    if (first && last && w.length > 2) push(1, w.length - 1);
    return out;
  }

  /* Other words players use for the same thing, tried only when the words as typed match
   * nothing: "red present" -> Red Gift, "necron helm" -> Necron's Helmet, "dark oak wood" ->
   * Dark Oak Log (Minecraft 1.8 called logs wood). Keys and values are key() forms. */
  var SYNONYM = {
    present: ["gift"], helm: ["helmet"], chest: ["chestplate"], cp: ["chestplate"], leg: ["legging"], pant: ["legging"],
    pick: ["pickaxe"], talis: ["talisman"], tali: ["talisman"], arti: ["artifact"], ench: ["enchanted"], gem: ["gemstone"],
    pot: ["potion"], bunny: ["rabbit"], armour: ["armor"], gold: ["golden"], wood: ["wooden", "log"], drag: ["dragon"],
    sup: ["superior"]
  };
  /* Every other way to say k, k itself left out. */
  function synonymForms(k) {
    var forms = [""];
    k.split(" ").forEach(function (w) {
      var alts = SYNONYM.hasOwnProperty(w) ? SYNONYM[w] : [w], next = [];
      forms.forEach(function (f) { alts.forEach(function (a) { next.push(f ? f + " " + a : a); }); });
      forms = next.slice(0, 8);
    });
    return forms.filter(function (f, i) { return f !== k && forms.indexOf(f) === i; });
  }
  function synonyms(k) { var f = synonymForms(k); return f.length ? f[0] : k; }

  /* Words of the prompt that most answers repeat. For "Name a Dungeon Blessing" every answer
   * is a "Blessing of ...", so the player can leave "blessing" out and type just "time".
   * Only the part naming the kind of thing counts: in "Name an item crafted with Carrot",
   * "Carrot on a Stick" must not turn into "stick". */
  var PROMPT_CUT = { by: 1, with: 1, from: 1, in: 1, on: 1, at: 1, that: 1, which: 1, who: 1, you: 1 };
  function impliedWords(prompt, answers) {
    var inPrompt = {}, count = {}, out = {}, head = norm(prompt).split(" ");
    for (var c = 0; c < head.length; c++) if (PROMPT_CUT[head[c]]) { head = head.slice(0, c); break; }
    key(head.join(" ")).split(" ").forEach(function (w) { if (w && w !== "name") inPrompt[w] = 1; });
    answers.forEach(function (a) {
      var seen = {};
      key(a.name).split(" ").forEach(function (w) {
        if (inPrompt[w] && !seen[w]) { seen[w] = 1; count[w] = (count[w] || 0) + 1; }
      });
    });
    Object.keys(count).forEach(function (w) { if (count[w] >= 3 && count[w] >= 0.6 * answers.length) out[w] = 1; });
    return out;
  }

  /* Build the lookup tables for one question.
   * answers: [{name, aliases:[...], kind}, ...] -> index used by match(). kind is the bank's
   * kind name ("Shard", "Pet"...), so a typed type word can be checked against it.
   * opts.prompt: the prompt text, so words it already says can be left out (not for
   * wordplay prompts, opts.wordplay, where those words are the whole challenge). */
  /* The same words in any order: "coin talisman" is Talisman of Coins. */
  function bagKey(k) { return k.split(" ").sort().join(" "); }

  function buildIndex(answers, generic, opts) {
    var exact = {}, cexact = {}, bag = {}, forms = [], vocab = {};
    var gen = {};
    (generic || []).concat(KIND_WORDS).forEach(function (g) { gen[g] = 1; });
    Object.keys(STOP).forEach(function (s) { gen[s] = 1; });

    // A real name (level 2) beats a known nickname (1), which beats a shortened name (0).
    // Two answers sharing a key at the same level make it ambiguous (i = -1); `all` keeps them.
    function put(map, k, i, level) {
      if (!k) return;
      var cur = map[k];
      if (cur === undefined || level > cur.level) { map[k] = { i: i, level: level, all: [i] }; return; }
      if (level < cur.level || cur.all.indexOf(i) >= 0) return;
      cur.all.push(i);
      cur.i = -1;
    }
    function add(k, words, i, level) {
      put(exact, k, i, level);
      put(cexact, k.replace(/ /g, ""), i, level);
      if (words.length > 1) put(bag, bagKey(k), i, level);
      forms.push({ i: i, words: words, c: k.replace(/ /g, ""), level: level });
      words.forEach(function (w) { vocab[w] = 1; });
    }
    var implied = opts && opts.prompt && !opts.wordplay ? impliedWords(opts.prompt, answers) : {};
    answers.forEach(function (a, i) {
      var names = [a.name].concat(a.aliases || []);
      names.forEach(function (n, j) {
        var k = key(n), words = k.split(" ");
        add(k, words, i, j === 0 ? 2 : 1);
        // run together, little words and all: "aspectofthedragons"
        put(cexact, norm(n).split(" ").map(sing).join(""), i, j === 0 ? 2 : 1);
        // without the words the prompt implies: "blessing time" -> "time"
        var short = words.filter(function (w) { return !implied[w]; }), sk = short.join(" ");
        if (sk && sk !== k && sk.replace(/ /g, "").length >= 3) add(sk, short, i, 0);
        // without a type word at either end: "gillsplash belt" -> "gillsplash", "wand healing" -> "healing"
        // (one word per end: "Green Gift Talisman" can be "green gift", not just "green")
        var lo = 0, hi = words.length;
        if (hi - lo > 1 && gen[words[lo]]) lo++;
        if (hi - lo > 1 && gen[words[hi - 1]]) hi--;
        var core = words.slice(lo, hi), ck = core.join(" ");
        if (ck && ck !== k && ck !== sk && ck.replace(/ /g, "").length >= 3) add(ck, core, i, 0);
      });
    });
    return { exact: exact, cexact: cexact, bag: bag, forms: forms, generic: gen, typed: typeWordSet(generic),
             answers: answers, vocab: vocab };
  }

  /* A misspelling of a word in this prompt's answers ("refiend" for "refined") is no extra word:
   * dropping it would land on the wrong answer (Mithril Pickaxe), and the typo step fixes it. */
  function misspelt(ix, w) {
    if (w.length < 2 || ix.vocab[w]) return false;
    var max = w.length >= 8 ? 2 : 1;
    for (var u in ix.vocab) {
      if (ix.vocab.hasOwnProperty(u) && Math.abs(u.length - w.length) <= max && osa(w, u, max) <= max) return true;
    }
    return false;
  }

  function hit(ix, k) { return ix.exact[k] || ix.cexact[k.replace(/ /g, "")] || null; }
  function lookup(ix, k) {
    var h = hit(ix, k);
    return h && h.i >= 0 ? h.i : -1;
  }

  /* The typed words appear together inside answer names. If only type words are left over
   * and the typed words say something of their own, that is the answer ("necron" -> Necron's
   * Armor); a long enough piece of a longer name is a suggestion ("handwarmers" -> Dwarven
   * Handwarmers). Several answers fitting only by type words is ambiguous. */
  function partial(ix, k) {
    var words = k.split(" "), kc = k.replace(/ /g, ""), cand = {}, n = 0;
    var specific = words.some(function (w) { return !ix.generic[w]; });
    ix.forms.forEach(function (f) {
      var L = f.words.length, m = words.length;
      if (L <= m) return;
      for (var s = 0; s + m <= L; s++) {
        var ok = true;
        for (var w = 0; w < m; w++) if (f.words[s + w] !== words[w]) { ok = false; break; }
        if (!ok) continue;
        var rest = f.words.slice(0, s).concat(f.words.slice(s + m));
        var generic = rest.every(function (r) { return ix.generic[r]; });
        if (generic || (kc.length >= 5 && kc.length >= 0.55 * f.c.length)) {
          if (!cand[f.i]) n++;
          cand[f.i] = Math.max(cand[f.i] || 0, generic ? 2 : 1);
        }
        break;
      }
    });
    var ids = Object.keys(cand).map(Number);
    if (n === 1) {
      return cand[ids[0]] === 2 && specific ? { kind: "exact", index: ids[0], via: "partial" }
                                            : { kind: "suggest", index: ids[0], via: "partial" };
    }
    if (n > 1 && specific && ids.every(function (i) { return cand[i] === 2; })) return { kind: "ambiguous", options: ids };
    return null;
  }

  /* Returns {kind:"exact"|"suggest"|"ambiguous"|"none", index, via, options} */
  function match(ix, input) {
    var k = key(input);
    if (!k) return { kind: "none" };
    var h = hit(ix, k);
    if (h && h.i >= 0) return { kind: "exact", index: h.i, via: "name" };
    var ambiguous = h ? h.all : null;

    // the same thing in other words: "red present" -> Red Gift
    var alts = synonymForms(k);
    for (var a = 0; a < alts.length; a++) {
      var hs = hit(ix, alts[a]);
      if (hs && hs.i >= 0) return { kind: "exact", index: hs.i, via: "synonym" };
      if (hs && !ambiguous) ambiguous = hs.all;
    }
    // "gillsplash" when there's a Gillsplash Belt and a Gillsplash Cloak: say which ones
    if (ambiguous) return { kind: "ambiguous", options: ambiguous.slice() };

    // the right words in another order: "coin talisman" -> Talisman of Coins
    var tries = [k].concat(alts);
    for (var t = 0; t < tries.length; t++) {
      if (tries[t].indexOf(" ") < 0) continue;
      var hb = ix.bag[bagKey(tries[t])];
      if (hb && hb.i >= 0) return { kind: "exact", index: hb.i, via: "order" };
      if (hb) return { kind: "ambiguous", options: hb.all.slice() };
    }

    // the name plus the word for what it is: "titanoboa shard" -> Titanoboa. Landing on a name
    // that was itself shortened only makes a suggestion ("superior dragon armor" in a helmet list).
    // A word that says it's something else is no typo either: "zealot pet" in a list of mobs.
    var contradicted = false;
    for (t = 0; t < tries.length; t++) {
      var trims = typeTrims(tries[t], ix.typed);
      for (var r = 0; r < trims.length; r++) {
        var tk = trims[r].k, cut = trims[r].cut;
        var ht = hit(ix, tk) || (tk.indexOf(" ") >= 0 ? ix.bag[bagKey(tk)] : null);
        if (!ht) continue;
        var fit = ht.all.filter(function (i) {
          var kind = ix.answers[i] && ix.answers[i].kind;
          return cut.every(function (w) { return typeFits(w, kind); });
        });
        if (!fit.length) { contradicted = true; continue; }
        if (fit.length > 1) return { kind: "ambiguous", options: fit };
        return { kind: ht.level >= 1 ? "exact" : "suggest", index: fit[0], via: "type" };
      }
    }
    if (contradicted) return { kind: "none" };

    // one word too many, anywhere: "diamond trophy hunter helmet" -> Diamond Hunter Helmet. Only a
    // suggestion, and only onto a full name or nickname of two words or more.
    for (t = 0; t < tries.length; t++) {
      var ew = tries[t].split(" "), pick = -1, clash = false;
      if (ew.length < 3) continue;
      for (var x = 0; x < ew.length && !clash; x++) {
        var he = ix.exact[ew.slice(0, x).concat(ew.slice(x + 1)).join(" ")];
        if (!he || he.level < 1 || misspelt(ix, ew[x])) continue;
        if (he.i < 0 || (pick >= 0 && pick !== he.i)) clash = true;
        else pick = he.i;
      }
      if (pick >= 0 && !clash) return { kind: "suggest", index: pick, via: "extra" };
    }

    // "smite 7" / "titanium drill 3": drop a trailing number and try again
    if (ROMAN_TAIL.test(k)) {
      var i = lookup(ix, k.replace(ROMAN_TAIL, ""));
      if (i >= 0) return { kind: "suggest", index: i, via: "number" };
    }

    for (var pt = 0; pt < tries.length; pt++) {
      var p = partial(ix, tries[pt]);
      if (p) return p;
    }

    // typo: small edit distance to exactly one answer (a real name beats a shortened one at
    // the same distance, so "snder" is still Sunder even with an "Ender" shortening around)
    var c = k.replace(/ /g, "");
    var best = Infinity, bestI = -1, tie = false;
    ix.forms.forEach(function (f) {
      var L = Math.max(c.length, f.c.length);
      var max = allowedEdits(Math.min(c.length, f.c.length));
      if (!max) return;
      if (Math.abs(c.length - f.c.length) > 0.3 * L) return;
      var d = osa(c, f.c, max);
      if (d > max) return;
      if (d > 1 && c.charAt(0) !== f.c.charAt(0)) return;
      var score = d * 3 + (2 - f.level);
      if (score < best) { best = score; bestI = f.i; tie = false; }
      else if (score === best && f.i !== bestI) tie = true;
    });
    if (bestI >= 0 && !tie) return { kind: "suggest", index: bestI, via: "typo", distance: Math.floor(best / 3) };
    return { kind: "none" };
  }

  root.RDMatch = { clean: clean, norm: norm, sing: sing, key: key, compact: compact, osa: osa,
                   synonyms: synonyms, synonymForms: synonymForms, typeWordSet: typeWordSet, typeTrims: typeTrims, typeFits: typeFits,
                   buildIndex: buildIndex, match: match };
  if (typeof module !== "undefined") module.exports = root.RDMatch;
})(typeof window !== "undefined" ? window : globalThis);
