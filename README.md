# Rare Drop

A Hypixel SkyBlock obscurity game. You get seven prompts like "Name a boss from the
Catacombs". Any real answer counts, but the fewer players who would say it, the more it
scores. Think Krillion-style obscurity scoring, with an original SkyBlock look.

Fan-made. Not affiliated with Hypixel, Mojang or Krillion.

## Play it

You only need Python 3. Nothing to install.

```bash
python3 serve.py
```

Then open <http://localhost:8000>. If port 8000 is taken, it tries the next free port up
to 8010 and prints the address.

- `python3 serve.py 8123` picks a port.
- `python3 serve.py --open` also opens your browser.
- `python3 serve.py --lan` lets phones and laptops on the same Wi-Fi join. It prints the
  address they should use.

Progress, streaks and stats are saved in your browser (localStorage). They stay on this
browser only.

## How a run works

- **7 prompts.** Each has a 3-second read, then a 25-second timer. In settings you can pick
  45 seconds or no timer (zen).
- **Wrong answers cost nothing but time.** If it's not a real answer you see "no drop".
  If it's a real SkyBlock thing from the wrong list you see "real, but not on this loot
  table". Keep typing until the timer runs out, or give up.
- **The answer is scored by how many players said it:**

| Tier | Points | Roughly |
|---|---|---|
| COMMON | 10 | the obvious answers |
| LOWBALLED | 15 | sounds obscure, but lots of people go for it (a trap) |
| RARE DROP! | 30 | less common |
| VERY RARE DROP! | 60 | few people said it |
| CRAZY RARE DROP! | 85 | hardly anyone said it |
| RNGESUS DROP! | 100 | the rarest answer (most prompts have one) |
| MISS | 0 | no answer |

- **Titles** for your total, out of 700: Hub Wanderer (0–150), Bazaar Flipper (151–250),
  Dungeon Regular (251–350), Sweat (351–449), RNGesus' Chosen (450+).
- **Results** show where you landed on the score curve, your drop log, and the full loot
  table for every prompt. That includes how many players said each answer and the RNGesus
  drop. Copy Result gives an emoji grid to paste anywhere.

## Modes

- **Daily Drop.** The same 7 prompts for everyone on a given date, with a streak counter.
  A new one unlocks at midnight.
- **Unlimited.** As many runs as you like. A prompt never repeats until you've seen all
  1,077. Settings has a difficulty pool: casual, mixed or sweaty.
- **Topic packs.** Seven prompts from one corner of the game, such as Slayer, Dungeons,
  Mining, Fishing, Pets, The Rift or Wordplay.

## Autocorrect

Like the real thing, it helps with typos without letting random words through:

- Exact names and common nicknames are accepted at once ("hype", "aotd", "lasr" and so on).
  So are plurals, missing apostrophes, any word order ("coin talisman" is Talisman of
  Coins) and little words like "of the", even mistyped ("aspect of teh dragons").
- The word for what a thing is can go either way. "gillsplash" is the Gillsplash Belt and
  "time" is the Blessing of Time; "titanoboa shard", "scatha pet" and "jake npc" work too.
  The word has to fit: "zealot pet" is not the Zealot.
- Other common words count: "red present" is Red Gift, "necron helm" is Necron's Helmet,
  "dark oak wood" is Dark Oak Log, "diamond trophy hunter helmet" is the Diamond Hunter
  Helmet. So do old names of renamed items: "nether wart pouch" is the Nether Wart Basket,
  "refined titanium pickaxe" the Polished Titanium Pickaxe.
- Close misspellings, a missing level number ("smite 7"), part of a longer name
  ("handwarmers") or one word too many ("livid shadow fury") become a suggestion:
  `“gunthers sneakrs” → Gunther's Sneakers`. Submit
  again (or click the suggestion) to confirm it, or keep editing. A suggestion never swaps
  one real thing for another: "superior dragon armor" won't become the helmet.
- If what you typed fits several answers ("gillsplash" with a belt and a cloak on the
  table), it asks which one you mean.
- Words of 4 letters or fewer are never treated as typos ("jake" won't become "James").
  Longer names allow 1–3 typos, depending on length. A suggestion is only made when exactly
  one answer fits.

## About the numbers

Nobody else has played this copy, so the crowd is simulated. Each answer gets an
estimated share of players, based on how well known it is. That estimate comes from:

- hand-tuned fame tables for bosses, NPCs, mobs, areas and so on;
- how many different players are selling an item on the auction house, so gear everyone
  uses (Helix Chopper, Juju Shortbow) counts as well known, and how much of a bazaar item
  changes hands in a week (Enchanted Baked Potato, Hot Potato Book);
- whether it's a plain Minecraft item: on "Name an item with X in its name", a short
  Minecraft name (Baked Potato for "Baked") is with the most common answers;
- prices, so a boss's big-money drop counts as the one people name first;
- how often an item appears in recipes, drops and shops;
- its rarity and requirements.

Player counts, tiers, the score curve and "better than X% of players" all come from a
seeded simulation of 4,000 players. That makes them stable from run to run, but they are
estimates, not real data.

## Where the data comes from

The question bank in `data/bank.js` is built from public data:

- the Hypixel SkyBlock API resources (items, collections, skills, election);
- [NotEnoughUpdates-REPO](https://github.com/NotEnoughUpdates/NotEnoughUpdates-REPO)
  (items, recipes, drops, RNG Meter loot, NPC shops, pets, mobs);
- [SkyHanni-REPO](https://github.com/SkyHanniStudios/SkyHanni-REPO) (enchantments, sea
  creatures, Garden visitors, trophy fish, slayers, island areas);
- a snapshot of the SkyBlock auction house and bazaar from the Hypixel API (who is selling
  what, and prices).

The included snapshot was built on 2026-12-06. It has 1,077 prompts, 7,890 different
answers and 25,380 answer slots.

Some answers come from more than one place. An item stat prompt counts what an item's
tooltip says it grants as well as its stat lines: a set bonus (Trophy Hunter armor's
Odger's Blessing gives Trophy Fish Chance), an ability, an upgrade or part (a drill engine's
Mining Speed, a bait's Sea Creature Chance), a buff (the Booster Cookie's +10 Magic Find) or
a power stone's stats. A pet stat prompt counts what a pet's abilities
grant as well as its base stats: the Flying Fish's Quick Reel gives Fishing Speed. Grants that
only apply sometimes (the Dolphin's, per player nearby) count but rank rarer. A dungeon
boss's drops include its chest loot from the RNG Meter lists (Livid Dye from Master Mode
Floor 5, the Recombobulator 3000, the Ultimate books). They also include a few drops that
NEU's tables miss, checked against the official wiki: Hot Potato Books and essence on every
floor, and the boss fragments the Watcher's Bonzo, Scarf and Livid drop. Loot every floor
shares ranks below each boss's own drops. "Name a mob found in the Catacombs" adds what
the Bestiary leaves out: the floor bosses, the Wither Lords (Goldor), the Watcher, Sadan's
Giants, and the mobs that fight beside Scarf, The Professor and Thorn (names checked against
the official wiki).

Some prompts are left out on purpose when the data can't back them up. For example there
are no "Name a shard from the Reptile family" prompts: the data lists no family for 91 of
the 325 shards (Titanoboa among them), so right answers would be marked wrong.

To rebuild it from fresh data after a SkyBlock update (needs `curl`, `unzip` and
`python3`):

```bash
bash tools/fetch_data.sh
```

This downloads everything, including every page of the auction house, into a new folder
under `.data-cache/` and rebuilds
`data/bank.js`. It also writes `data/build-report.txt`, which lists every prompt that was
dropped and why. Reload the page afterwards. Builds are repeatable: the same input data
always gives the same prompts, answers and scores.

## Files

| Path | What it is |
|---|---|
| `index.html`, `css/style.css` | the page and its look |
| `js/game.js` | screens, timer, scoring, results, stats, settings |
| `js/match.js` | answer matching and autocorrect |
| `js/sim.js` | the simulated crowd, percentiles and score curve |
| `js/pick.js` | picks the 7 prompts for each run |
| `data/bank.js` | the generated question bank |
| `tools/build_bank.py` | builds the bank from the downloaded data |
| `tools/fame.py`, `tools/curated.py` | fame tables, aliases and hand-written prompts |
| `tools/textnorm.py` | name normalisation; mirrors the matcher in `js/match.js` |
| `tools/market.py` | sums up the auction house and bazaar snapshot for the build |
| `tools/fetch_data.sh` | downloads fresh data and rebuilds |
| `serve.py` | the local web server |

To start over, open settings (the gear) and reset seen prompts, or reset everything.
