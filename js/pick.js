/* Rare Drop — choosing the 7 prompts for a run.
 *
 * Pure functions (no DOM), so they can be tested with node.
 * Each run walks a difficulty arc (easy -> hard), keeps look-alike prompts
 * apart (at most one "starts with" prompt and one "in its name" prompt),
 * and never repeats a prompt inside one run.
 */
(function (root) {
  "use strict";

  var PER_GAME = 7;

  // q.d: 0 easy, 1 medium, 2 hard, 3 brutal
  var SLOTS = {
    mixed: [0, 0, 1, 1, 2, 1, 2],
    casual: [0, 0, 0, 1, 0, 1, 1],
    sweaty: [1, 2, 2, 1, 2, 3, 2]
  };

  // Families that are variations on one idea count as one group.
  function groupOf(f) {
    if (/^letter\./.test(f)) return "letter";
    if (/^word/.test(f)) return "word";
    return f;
  }

  function bias(g) {
    if (g === "letter") return 0.6;
    if (g === "word") return 0.8;
    if (/^curated\./.test(g)) return 1.6;
    return 1;
  }

  function create(questions) {
    var size = {};
    questions.forEach(function (q) { var g = groupOf(q.f); size[g] = (size[g] || 0) + 1; });

    function weight(q) { var g = groupOf(q.f); return bias(g) / Math.sqrt(size[g]); }

    function weighted(rng, list) {
      var tot = 0, i;
      for (i = 0; i < list.length; i++) tot += weight(list[i]);
      var r = rng() * tot;
      for (i = 0; i < list.length; i++) { r -= weight(list[i]); if (r <= 0) return list[i]; }
      return list[list.length - 1];
    }

    /* opts: {slots, pool (array of q), maxFam, maxTopic, brutalChance}
     * Returns PER_GAME questions (fewer only if the pool is tiny). */
    function pick(rng, opts) {
      var pool = opts.pool || questions;
      var slots = (opts.slots || SLOTS.mixed).slice();
      if (opts.brutalChance && rng() < opts.brutalChance) slots[slots.length - 1] = 3;
      var maxFam = opts.maxFam || 1, maxTopic = opts.maxTopic || 2;
      var chosen = [], used = {}, grp = {}, topic = {};

      function free(q, mf, mt) {
        return !used[q.id] && (grp[groupOf(q.f)] || 0) < mf && (topic[q.c] || 0) < mt;
      }
      function near(q, d) { return d === 3 ? q.d === 2 : Math.abs(q.d - d) === 1; }

      slots.forEach(function (d) {
        var passes = [
          function (q) { return q.d === d && free(q, maxFam, maxTopic); },
          function (q) { return near(q, d) && free(q, maxFam, maxTopic); },
          function (q) { return free(q, maxFam, maxTopic); },
          function (q) { return q.d === d && free(q, maxFam + 1, maxTopic + 2); },
          function (q) { return free(q, maxFam + 1, maxTopic + 2); },
          function (q) { return q.d === d && !used[q.id]; },
          function (q) { return !used[q.id]; }
        ];
        for (var p = 0; p < passes.length; p++) {
          var cands = pool.filter(passes[p]);
          if (!cands.length) continue;
          var q = weighted(rng, cands);
          chosen.push(q);
          used[q.id] = 1;
          var g = groupOf(q.f);
          grp[g] = (grp[g] || 0) + 1;
          topic[q.c] = (topic[q.c] || 0) + 1;
          return;
        }
      });
      return chosen;
    }

    return { pick: pick, groupOf: groupOf };
  }

  root.RDPick = { PER_GAME: PER_GAME, SLOTS: SLOTS, create: create };
  if (typeof module !== "undefined") module.exports = root.RDPick;
})(typeof window !== "undefined" ? window : globalThis);
