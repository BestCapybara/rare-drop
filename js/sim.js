/* Rare Drop — the simulated crowd.
 *
 * Nobody else is playing on your localhost, so the "other players" are a
 * seeded simulation built from each answer's estimated share. It is the same
 * for everyone who plays the same daily drop, and stable across reloads.
 */
(function (root) {
  "use strict";

  var POINTS = [10, 15, 30, 60, 85, 100];

  function hash(str) {
    var h = 2166136261;
    for (var i = 0; i < str.length; i++) { h ^= str.charCodeAt(i); h = Math.imul(h, 16777619); }
    return h >>> 0;
  }

  function rng(seed) {
    var a = typeof seed === "string" ? hash(seed) : seed >>> 0;
    return function () {
      a = (a + 0x6D2B79F5) | 0;
      var t = Math.imul(a ^ (a >>> 15), 1 | a);
      t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };
  }

  /* How many simulated players answered this prompt. */
  function crowd(qid, salt) {
    var r = rng(qid + "|" + (salt || "rd"));
    return Math.round(2200 + r() * 9800);
  }

  /* answers: [[entityIndex, tier, sharePpm], ...] */
  function chose(share, total) {
    return Math.round(share / 1e6 * total);
  }

  var TYPES = [
    { w: 0.45, gamma: 1.25, miss: 1.45 },  // casual
    { w: 0.40, gamma: 1.0, miss: 1.0 },    // regular
    { w: 0.15, gamma: 0.7, miss: 0.55 }    // sweat: digs for obscure picks
  ];

  /* Distribution of points for one prompt and one player type. */
  function pointDist(q, type) {
    var miss = Math.min(0.9, q.m * type.miss);
    var tot = 0, by = [0, 0, 0, 0, 0, 0];
    q.a.forEach(function (a) {
      var w = Math.pow(Math.max(a[2], 1), type.gamma);
      tot += w; by[a[1]] += w;
    });
    var out = [{ p: 0, c: miss }], acc = miss;
    for (var t = 0; t < 6; t++) {
      if (!by[t]) continue;
      acc += (1 - miss) * by[t] / tot;
      out.push({ p: POINTS[t], c: acc });
    }
    out[out.length - 1].c = 1;
    return out;
  }

  /* Simulate a field of players over the same prompts. Returns sorted scores. */
  function field(questions, seed, n) {
    n = n || 4000;
    var r = rng(seed);
    var dists = TYPES.map(function (t) { return questions.map(function (q) { return pointDist(q, t); }); });
    var scores = new Array(n);
    for (var i = 0; i < n; i++) {
      var x = r(), ti = x < TYPES[0].w ? 0 : x < TYPES[0].w + TYPES[1].w ? 1 : 2;
      var s = 0;
      for (var j = 0; j < questions.length; j++) {
        var d = dists[ti][j], u = r();
        for (var k = 0; k < d.length; k++) { if (u <= d[k].c) { s += d[k].p; break; } }
      }
      scores[i] = s;
    }
    scores.sort(function (a, b) { return a - b; });
    return scores;
  }

  function percentile(scores, score) {
    var below = 0, same = 0;
    for (var i = 0; i < scores.length; i++) {
      if (scores[i] < score) below++;
      else if (scores[i] === score) same++;
    }
    return Math.round(100 * (below + same * 0.5) / scores.length);
  }

  /* Smoothed density for the bell curve: [{x, y}] over 0..max. */
  function density(scores, max, bins) {
    bins = bins || 70;
    var h = new Array(bins + 1).fill(0), w = max / bins;
    scores.forEach(function (s) { h[Math.min(bins, Math.round(s / w))]++; });
    var bw = 2.2, out = [];
    for (var i = 0; i <= bins; i++) {
      var v = 0;
      for (var j = Math.max(0, i - 8); j <= Math.min(bins, i + 8); j++) {
        v += h[j] * Math.exp(-((i - j) * (i - j)) / (2 * bw * bw));
      }
      out.push({ x: i * w, y: v });
    }
    return out;
  }

  root.RDSim = { POINTS: POINTS, hash: hash, rng: rng, crowd: crowd, chose: chose, field: field,
                 percentile: percentile, density: density };
  if (typeof module !== "undefined") module.exports = root.RDSim;
})(typeof window !== "undefined" ? window : globalThis);
