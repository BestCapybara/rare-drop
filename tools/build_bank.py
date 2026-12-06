#!/usr/bin/env python3
"""Build the Rare Drop question bank (data/bank.js) from public SkyBlock data.

Inputs (tools/fetch_data.sh downloads them):
  * Hypixel public API resources: items, collections, skills, election
  * NotEnoughUpdates-REPO: items (NPCs, mobs, pets, recipes, shops), constants
  * SkyHanni-REPO: sea creatures, garden visitors, trophy fish, slayers, areas
  * optional: an auction house and bazaar snapshot summarised by tools/market.py
    (how many players sell an item, and its price)

Run it with -I so nothing in the data folders can shadow a module:
  python3 -I tools/build_bank.py --hypixel DIR --neu DIR --skyhanni DIR [--market FILE] \\
      --out data/bank.js --report data/build-report.txt
"""
import argparse
import collections
import datetime
import hashlib
import json
import math
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from textnorm import clean, norm, key, sing, STOP  # noqa: E402
from fame import FAME, ALIASES, TRAPS, GENERIC_WORDS, VANILLA_PHRASES  # noqa: E402
from curated import CURATED  # noqa: E402

ROMAN = ["", "I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X", "XI", "XII"]
ROMAN_RE = re.compile(r"\s+(?:[IVX]+|\d+)$")
RARITIES = ["COMMON", "UNCOMMON", "RARE", "EPIC", "LEGENDARY", "MYTHIC", "DIVINE"]

STAT_LABEL = {
    "DAMAGE": "Damage", "STRENGTH": "Strength", "CRITICAL_DAMAGE": "Crit Damage",
    "CRITICAL_CHANCE": "Crit Chance", "INTELLIGENCE": "Intelligence", "FEROCITY": "Ferocity",
    "MAGIC_FIND": "Magic Find", "PET_LUCK": "Pet Luck", "SEA_CREATURE_CHANCE": "Sea Creature Chance",
    "FISHING_SPEED": "Fishing Speed", "MINING_SPEED": "Mining Speed", "MINING_FORTUNE": "Mining Fortune",
    "FARMING_FORTUNE": "Farming Fortune", "FORAGING_FORTUNE": "Foraging Fortune",
    "ATTACK_SPEED": "Bonus Attack Speed", "WEAPON_ABILITY_DAMAGE": "Ability Damage",
    "ABILITY_DAMAGE_PERCENT": "Ability Damage", "TRUE_DEFENSE": "True Defense", "HEALTH": "Health",
    "DEFENSE": "Defense", "WALK_SPEED": "Speed", "HEALTH_REGENERATION": "Health Regen",
    "VITALITY": "Vitality", "MENDING": "Mending", "BREAKING_POWER": "Breaking Power",
    "PRISTINE": "Pristine", "COLD_RESISTANCE": "Cold Resistance", "HEAT_RESISTANCE": "Heat Resistance",
    "PRESSURE_RESISTANCE": "Pressure Resistance", "RIFT_TIME": "Rift Time",
    "TROPHY_FISH_CHANCE": "Trophy Fish Chance", "TREASURE_CHANCE": "Treasure Chance",
    "SWEEP": "Sweep", "BONUS_PEST_CHANCE": "Bonus Pest Chance", "SWING_RANGE": "Swing Range",
    "FEAR": "Fear", "GEMSTONE_FORTUNE": "Gemstone Fortune", "BLOCK_FORTUNE": "Block Fortune",
    "RESPIRATION": "Respiration", "PULL": "Pull", "DOUBLE_HOOK_CHANCE": "Double Hook Chance",
    "MANA_REGEN": "Mana Regen", "RIFT_DAMAGE": "Rift Damage", "RIFT_HEALTH": "Rift Health",
    "RIFT_INTELLIGENCE": "Rift Intelligence", "RIFT_WALK_SPEED": "Rift Speed",
    "RIFT_MANA_REGEN": "Rift Mana Regen", "HUNTER_FORTUNE": "Hunter Fortune",
}
CAT_SINGULAR = {
    "SWORD": "sword", "BOW": "bow", "FISHING_ROD": "fishing rod", "PICKAXE": "pickaxe", "DRILL": "drill",
    "AXE": "axe", "WAND": "wand", "FARMING_TOOL": "farming tool", "ACCESSORY": "accessory",
    "HELMET": "helmet", "CHESTPLATE": "chestplate", "LEGGINGS": "pair of leggings", "BOOTS": "pair of boots",
    "NECKLACE": "necklace", "CLOAK": "cloak", "BELT": "belt", "GLOVES": "pair of gloves",
    "BRACELET": "bracelet", "REFORGE_STONE": "reforge stone", "PET_ITEM": "pet item", "SACK": "sack",
    "DEPLOYABLE": "deployable", "BAIT": "fishing bait", "ARROW": "arrow", "LONGSWORD": "longsword",
    "GAUNTLET": "gauntlet", "SPADE": "spade or shovel", "SHEARS": "pair of shears",
}
CAT_TOPIC = {
    "SWORD": "Combat", "BOW": "Combat", "WAND": "Combat", "LONGSWORD": "Combat", "FISHING_ROD": "Fishing",
    "BAIT": "Fishing", "PICKAXE": "Mining", "DRILL": "Mining", "GAUNTLET": "Mining", "AXE": "Foraging",
    "FARMING_TOOL": "Farming", "ACCESSORY": "Items", "HELMET": "Items", "CHESTPLATE": "Items",
    "LEGGINGS": "Items", "BOOTS": "Items", "NECKLACE": "Items", "CLOAK": "Items", "BELT": "Items",
    "GLOVES": "Items", "BRACELET": "Items", "REFORGE_STONE": "Items", "PET_ITEM": "Pets",
    "SACK": "Items", "DEPLOYABLE": "Items", "ARROW": "Combat", "SPADE": "Events",
}
KIND_LABEL = {
    "item": "Item", "armorset": "Armor set", "mob": "Mob", "sea": "Sea creature", "npc": "NPC",
    "pet": "Pet", "enchant": "Enchantment", "reforge": "Reforge", "collection": "Collection",
    "skill": "Skill", "island": "Island", "area": "Area", "mayor": "Mayor", "perk": "Perk",
    "visitor": "Garden visitor", "shard": "Shard", "rabbit": "Rabbit", "minion": "Minion",
    "ability": "Ability", "setbonus": "Set bonus", "trophy": "Trophy fish", "potion": "Potion",
    "power": "Accessory power", "misc": "",
}
BAD_NAME = re.compile(r"\{|\[Lvl|^Unknown\b|Dummy|\bTEST\b|^Test (?!of\b)|Debug|^null$|Placeholder|\?\?\?|"
                      r"^[a-z]+(?:_[a-z]+)+$|^Salvage Old Attributes$|\bPreview\b|\(Right-Click\)|\((?:FREE|Old|Refund|Untradable|Click|No Spread|Random Color|Quest|Year \d+)\)")


# Dyes and skins sell for a fortune but are collectibles, not something players name.
COSMETIC_ID = re.compile(r"^(?:DYE_|PET_SKIN_)|_SKIN$")


def a_an(phrase):
    first = phrase.strip().split()[0] if phrase.strip() else ""
    letter = first[:1].lower()
    if first.isupper() and len(first) > 1:
        return "an" if letter in "aeiou" else "a"
    if first.lower().startswith(("uni", "use", "one")):
        return "a"
    return "an" if letter in "aeiou" else "a"


def jload(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def hnum(v):
    v = float(v)
    return ("%+d" % v) if v == int(v) else ("%+.1f" % v)


def title_id(s):
    return " ".join(w.capitalize() for w in str(s).replace("-", " ").replace("_", " ").split())


def stat_label(k):
    return STAT_LABEL.get(k.upper()) or title_id(k)


# =================================================================== inputs
def neu_id(iid):
    """NEU, and this script, write an item's damage value after a dash ("LOG_2-1" is Dark Oak
    Log) and keep a colon for a count ("ENCHANTED_DIAMOND:32"). The Hypixel API puts the damage
    value after a colon ("LOG_2:1"), so its ids are turned into NEU ids on the way in. Without
    that, "LOG_2:1" reads as one Acacia Log and Dark Oak Log goes missing."""
    base, sep, dmg = (iid or "").partition(":")
    return f"{base}-{dmg}" if sep and dmg.isdigit() else iid


class Src:
    def __init__(self, hy, neu, sh, market=None):
        self.neu_dir, self.sh_dir = neu, sh
        # Auction house and bazaar snapshot from tools/market.py (optional)
        m = jload(market) if market else {}
        self.market = {side: {neu_id(k): v for k, v in (m.get(side) or {}).items()} for side in ("ah", "bz")}
        self.items = {neu_id(i["id"]): i for i in jload(os.path.join(hy, "items.json"))["items"]}
        self.collections = jload(os.path.join(hy, "collections.json"))["collections"]
        self.skills = jload(os.path.join(hy, "skills.json"))["skills"]
        self.election = jload(os.path.join(hy, "election.json"))
        self.neu = {}
        d = os.path.join(neu, "items")
        for f in sorted(os.listdir(d)):
            if f.endswith(".json"):
                try:
                    j = jload(os.path.join(d, f))
                except (ValueError, OSError):
                    continue
                if isinstance(j, dict):
                    self.neu[j.get("internalname") or f[:-5]] = j

    def nc(self, name):
        return jload(os.path.join(self.neu_dir, "constants", name))

    def sc(self, *parts):
        return jload(os.path.join(self.sh_dir, "constants", *parts))


# ================================================================= entities
class Ent:
    __slots__ = ("kind", "name", "key", "fact", "aliases", "base", "dom", "idx", "fact_rank", "owned")

    def __init__(self, kind, name, fact, base, dom):
        self.kind, self.name, self.key = kind, name, key(name)
        self.fact, self.base, self.dom = fact or "", float(base), dom or kind
        self.aliases, self.idx = [], None
        self.fact_rank = None   # set when the fact came from an item id (see ItemIndex.ent)
        self.owned = 0.0        # fame from how many players sell it (ItemIndex.owned_fame)


ENTS = {}


def symbols(s):
    return sum(1 for c in s if not (c.isalnum() or c in " '-.&!,()"))


def ent(kind, name, fact="", base=30, dom=None, aliases=()):
    name = re.sub(r"^[^\w\"'(]+\s*", "", clean(name))
    if not name or not key(name) or BAD_NAME.search(name):
        return None
    k = (kind, key(name))
    e = ENTS.get(k)
    if e is None:
        e = ENTS[k] = Ent(kind, name, fact, base, dom)
        for a in auto_aliases(name) + ALIAS_K.get(e.key, []):
            add_alias(e, a)
    else:
        if fact and not e.fact:
            e.fact = fact
        e.base = max(e.base, float(base))
        if symbols(name) < symbols(e.name):
            e.name = name
    for a in aliases:
        add_alias(e, a)
    return e


def add_alias(e, a):
    if a and key(a) and key(a) != e.key and a not in e.aliases:
        e.aliases.append(a)


def auto_aliases(name):
    out = []
    if "(" in name:
        out.append(re.sub(r"\s*\([^)]*\)", "", name))
    m = re.match(r"^(.{3,}?) the [A-Z].*$", name)
    if m and key(m.group(1)) not in GENERIC:
        out.append(m.group(1))
    if ROMAN_RE.search(name) and len(name.split()) > 1:
        out.append(ROMAN_RE.sub("", name))
    return [a for a in out if a.strip() and a != name]


FAME_K = {dom: {key(n): v for n, v in d.items()} for dom, d in FAME.items()}
FAME_HIT = collections.defaultdict(set)
TRAP_K = {dom: {key(n) for n in names} for dom, names in TRAPS.items()}
ALIAS_K = collections.defaultdict(list)
for _n, _al in ALIASES.items():
    ALIAS_K[key(_n)].extend(_al)
VANILLA_K = {key(p) for p in VANILLA_PHRASES if p}
# Every plain Minecraft item (NEU marks them "vanilla"), filled in by ItemIndex: Baked Potato is
# the answer anyone gives for "Baked", well before Freshly Baked Heirloom.
VANILLA_ITEM_K = set()
GENERIC = {sing(w) for w in GENERIC_WORDS}


def fame_of(e, dom=None):
    # How many players are selling it right now beats an old guess: new gear everyone uses
    # (Blossom Belt, Helix Chopper) is famous even where the table rates it low.
    return max(_fame_of(e, dom), e.owned)


def _fame_of(e, dom=None):
    dom = dom or e.dom
    table = FAME_K.get(dom, {})
    if e.key in table:
        FAME_HIT[dom].add(e.key)
        return float(table[e.key])
    group = next((g for g in RELATED if dom in g), {dom})
    other = max((t[e.key] for d, t in FAME_K.items() if d != dom and d in group and e.key in t), default=0)
    if other:
        FAME_HIT["(cross)"].add(e.key)
    f = max(e.base, other * 0.6)
    if e.key in VANILLA_K and dom in ("item", "collection", "mob", "sea", "armorset"):
        f = max(f, 180.0)
    elif e.key in VANILLA_ITEM_K and dom in ("item", "collection", "armorset"):
        f = max(f, 120.0)
    return f


RELATED = [{"item", "collection", "minion", "armorset"}, {"mob", "sea"}, {"npc", "visitor", "mayor"}]


def is_trap(e, dom=None):
    return e.key in TRAP_K.get(dom or e.dom, ())


# ================================================================ questions
QUESTIONS, DROPPED = [], []
QIDS = set()


def _unit(text):
    """A stable number in [0, 1) from a string."""
    return int(hashlib.md5(text.encode()).hexdigest()[:8], 16) / 2 ** 32


def subject_fame(dom, name, default=30.0):
    """How well known the thing a prompt is about is (an NPC, a mob, an ingredient)."""
    return float(FAME_K.get(dom, {}).get(key(name), default))


def add_q(qid, prompt, cat, fam, ents, note=None, dom=None, min_n=6, max_n=6000, fame_fn=None, subj=None):
    if qid in QIDS:
        raise SystemExit(f"duplicate question id {qid}")
    seen = {}
    for e in ents:
        if e is None:
            continue
        f = fame_fn(e) if fame_fn else fame_of(e, dom)
        prev = seen.get(e.key)
        if prev is None or f > prev[1]:
            seen[e.key] = (e, f, is_trap(e, dom))
    answers = list(seen.values())
    # Four or more answers with identical fame means there's no signal to rank them by.
    # Spread them a little (the same way every build) so they don't all share one tier.
    same = collections.defaultdict(list)
    for i, (_, f, _) in enumerate(answers):
        same[round(f, 6)].append(i)
    for idxs in same.values():
        if len(idxs) >= 4:
            for i in idxs:
                e, f, t = answers[i]
                answers[i] = (e, f * (0.72 + 0.56 * _unit(e.key)), t)
    if not (min_n <= len(answers) <= max_n):
        DROPPED.append((qid, prompt, f"{len(answers)} answers"))
        return None
    top5 = sum(sorted((f for _, f, _ in answers), reverse=True)[:5])
    if top5 < 70:
        DROPPED.append((qid, prompt, f"too obscure (top5 fame {top5:.0f})"))
        return None
    QIDS.add(qid)
    q = dict(id=qid, prompt=prompt, note=note, cat=cat, fam=fam, answers=answers, subj=subj)
    QUESTIONS.append(q)
    return q


# ==================================================================== items
class ItemIndex:
    """Names, facts, sources and fame signals for every item id."""

    def __init__(self, S):
        self.S = S
        self.ref = collections.Counter()
        self.sold_by = collections.defaultdict(list)
        self.dropped_by = collections.defaultdict(list)
        self.crafted = collections.defaultdict(set)    # ingredient -> results
        self.forged = collections.defaultdict(set)     # result -> inputs
        self.ability, self.setbonus = {}, {}
        self.cache = {}
        pets = S.nc("pets.json")
        self.pet_type = dict(pets.get("pet_types", {}))
        self.pet_ids = set(self.pet_type) | set(S.nc("petnums.json"))
        self.pet_display = dict(pets.get("id_to_display_name", {}))
        self.ench_names = {}
        for grp in S.sc("Enchants.json").values():
            for lore, v in grp.items():
                self.ench_names[(v.get("nbtName") or lore).lower()] = v.get("loreName") or title_id(lore)
        self._scan_neu()
        self._canon_names()
        self._id_aliases()
        VANILLA_ITEM_K.update(key(n) for i, n in self.canon.items() if (S.neu.get(i) or {}).get("vanilla"))

    def _id_aliases(self):
        """An item's id often keeps the name it had before a rename: NETHER_WART_POUCH is the
        Nether Wart Basket, REFINED_TITANIUM_PICKAXE the Polished Titanium Pickaxe. When the id
        reads as the name with one word swapped, that old name counts too, unless another item
        is called that."""
        self.id_alias = {}
        names = {key(n) for i, n in self.canon.items() if not self.placeholder(i)}
        for iid, n in self.canon.items():
            it = self.S.items.get(iid) or {}
            if "-" in iid or it.get("generator") or it.get("category") in ("COSMETIC", "DUNGEON_PASS"):
                continue
            old = " ".join(w.capitalize() for w in iid.lower().split("_"))
            a, b = key(old).split(), key(n).split()
            if len(a) >= 3 and len(a) == len(b) and sum(x != y for x, y in zip(a, b)) == 1 and key(old) not in names:
                self.id_alias[iid] = old

    def placeholder(self, iid):
        """Dungeon class abilities sit in the item list as hotbar icons (Wish, Castle of Stone,
        the Archer's "Machine Gun Bow"). Nobody owns one, so they are not items to name."""
        it = self.it(iid)
        return bool(it.get("dungeon_item") and not it.get("category")
                    and (re.search(r"_(?:ABILITY|ULTIMATE)$", iid) or it.get("material") == "BEDROCK"))

    def _scan_neu(self):
        for iid, j in self.S.neu.items():
            grid = j.get("recipe")
            if isinstance(grid, dict):
                self._grid(iid, grid)
            for r in j.get("recipes") or []:
                t = r.get("type")
                if t == "crafting":
                    self._grid(r.get("overrideOutputId") or iid, r)
                elif t == "forge":
                    out = r.get("overrideOutputId") or iid
                    for x in r.get("inputs") or []:
                        self.ref[x.split(":")[0]] += 1
                        self.forged[out].add(x.split(":")[0])
                elif t == "npc_shop" and r.get("result"):
                    self.ref[r["result"].split(":")[0]] += 2
                elif t == "drops":
                    for d in r.get("drops") or []:
                        if d.get("id"):
                            self.ref[d["id"].split(":")[0]] += 1
                elif t == "trade" and r.get("result"):
                    self.ref[str(r["result"]).split(":")[0]] += 1
            for line in j.get("lore") or []:
                s = clean(line)
                if s.startswith(("Ability: ", "Item Ability: ")):
                    ab = re.sub(r"(\s+[A-Z]{2,})+$", "", s.split(":", 1)[1]).strip()
                    if ab and iid not in self.ability:
                        self.ability[iid] = ab
                elif s.startswith("Full Set Bonus: "):
                    sb = re.sub(r"\s*\(\d+/\d+\)$", "", s.split(":", 1)[1]).strip()
                    if sb and iid not in self.setbonus:
                        self.setbonus[iid] = sb

    def _grid(self, out, grid):
        for slot in ("A1", "A2", "A3", "B1", "B2", "B3", "C1", "C2", "C3"):
            v = grid.get(slot)
            if v:
                ing = v.split(":")[0]
                self.ref[ing] += 1
                if ing != out:
                    self.crafted[ing].add(out)

    def _canon_names(self):
        """Collapse minion tiers and Kuudra prefixes onto one name."""
        self.canon = {}
        by_key = {}
        for iid, it in self.S.items.items():
            n = clean(it.get("name"))
            if it.get("generator"):
                n = re.sub(r"\s+[IVXivx]+$", "", n)
            n = re.sub(r"\s+Mk\. [IVX]+$|\s+-\s+Tier [IVX0-9]+$", "", n)
            self.canon[iid] = n
            by_key.setdefault(key(n), iid)
        for iid, n in list(self.canon.items()):
            m = re.match(r"^(Hot|Burning|Fiery|Infernal) (.+)$", n)
            if m and key(m.group(2)) in by_key:
                self.canon[iid] = clean(self.S.items[by_key[key(m.group(2))]].get("name"))

    def name(self, iid):
        iid = (iid or "").split(":")[0]
        if not iid or iid.startswith("SKYBLOCK_COIN"):
            return None
        if iid in self.canon:
            return self.canon[iid]
        j = self.S.neu.get(iid)
        if not j:
            return None
        n = re.sub(r"^\[Lvl \{LVL\}\]\s*", "", clean(j.get("displayname")))
        base = iid.split(";")[0]
        lvl = iid.split(";")[1] if ";" in iid else ""
        if lvl and base in self.pet_ids:
            n = self.pet_display.get(base, n) + " Pet"
        elif lvl.isdigit() and base.lower() in self.ench_names:
            n = self.ench_names[base.lower()] + (" " + ROMAN[int(lvl)] if 0 < int(lvl) < len(ROMAN) else "")
        return n or None

    def it(self, iid):
        return self.S.items.get(iid) or {}

    def _market_id(self, iid):
        base, _, lvl = (iid or "").partition(";")
        return f"{base};PET" if lvl and base in self.pet_ids else iid

    def sellers(self, iid):
        """How many different players have it up on the auction house right now."""
        return (self.S.market["ah"].get(self._market_id(iid)) or [0])[0]

    def price(self, iid):
        """What one sells for: the bazaar's price, else the median auction BIN."""
        bz = self.S.market["bz"].get(iid)
        if bz and bz[0]:
            return bz[0]
        ah = self.S.market["ah"].get(self._market_id(iid))
        return ah[2] if ah else 0

    def owned_fame(self, iid):
        """Fame from how many players sell it: gear everyone's using (Helix Chopper,
        Juju Shortbow) is well known even when no recipe uses it."""
        if COSMETIC_ID.search(iid or ""):
            return 0.0
        # Bazaar goods never reach the auction house; how much of one changes hands in a week
        # says the same thing (Enchanted Baked Potato, Hot Potato Book, Enchanted Potato).
        bz = self.S.market["bz"].get(iid) or []
        traded = min(200.0, 12 * math.log2(1 + bz[1] / 1000)) if len(bz) > 1 and bz[1] > 0 else 0.0
        s = self.sellers(iid)
        if s < 3:
            return traded
        per = 28.0
        if self.it(iid).get("dungeon_item") and self.price(iid) < 1e6:
            per = 14.0   # dungeon loot people sell off, not gear they chase
        elif ";" in iid and iid.split(";")[0] in self.pet_ids:
            per = 17.0   # a popular pet isn't a well-known recipe or shop item
        return max(traded, min(230.0, 30 + per * math.log2(1 + s)))

    def base(self, iid):
        it = self.it(iid)
        b = 20 + 11 * math.log2(1 + self.ref[iid])
        b += {"RARE": 4, "EPIC": 8, "LEGENDARY": 14, "MYTHIC": 18}.get(it.get("tier"), 0)
        if it.get("museum_data"):
            b += 6
        if self.sold_by.get(iid):
            b += 8
        words = len(norm(self.name(iid) or iid).split())
        if words > 3:
            b -= 4 * (words - 3)
        return max(8.0, min(200.0, b))

    def req_text(self, r):
        t = r.get("type")
        if t == "SKILL":
            return f"Requires {title_id(r.get('skill'))} {r.get('level')}"
        if t == "SLAYER":
            return f"Requires {title_id(r.get('slayer_boss_type'))} Slayer {r.get('level')}"
        if t == "DUNGEON_TIER":
            tier = r.get("tier", 0)
            return "Requires an Entrance completion" if not tier else f"Requires Floor {ROMAN[tier] if tier < len(ROMAN) else tier} completion"
        if t == "DUNGEON_SKILL":
            return f"Requires Catacombs {r.get('level')}"
        if t == "KUUDRA_COMPLETION":
            kt = r.get("kuudra_tier") or "NONE"
            return f"Requires a {'Basic' if kt == 'NONE' else title_id(kt)} Kuudra completion"
        if t == "GARDEN_LEVEL":
            return f"Requires Garden level {r.get('level')}"
        if t == "HEART_OF_THE_MOUNTAIN":
            return f"Requires HOTM {r.get('tier')}"
        if t == "COLLECTION":
            return f"Requires {title_id(r.get('collection'))} collection {ROMAN[r['tier']] if isinstance(r.get('tier'), int) and r['tier'] < len(ROMAN) else r.get('tier')}"
        if t == "CRIMSON_ISLE_REPUTATION":
            return f"Requires {r.get('reputation')} {title_id(r.get('faction'))} reputation"
        return None

    def dropped_text(self, iid):
        mobs = sorted(set(self.dropped_by.get(iid) or ()))
        if len(mobs) <= 1:
            return f"Drops from {mobs[0]}" if mobs else None
        common = " ".join(common_words(mobs, from_end=True))
        if common and key(common) not in GENERIC:
            return f"Drops from {len(mobs)} kinds of {common}"
        return f"Drops from {mobs[0]} and {len(mobs) - 1} more"

    def fact(self, iid):
        it = self.it(iid)
        tier, cat = it.get("tier"), it.get("category")
        base, _, lvl = iid.partition(";")
        if not it and lvl.isdigit() and base in self.pet_ids and int(lvl) < len(RARITIES):
            tier, cat = RARITIES[int(lvl)], "PET"
        head = " ".join(x for x in [(tier or "").replace("_", " ") if tier != "UNOBTAINABLE" else "",
                                    (CAT_SINGULAR.get(cat) or title_id(cat if cat and cat != "NONE" else "")).replace("pair of ", "").upper()] if x)
        detail = None
        if self.ability.get(iid):
            detail = f"Ability: {self.ability[iid]}"
        elif self.setbonus.get(iid):
            detail = f"Full Set Bonus: {self.setbonus[iid]}"
        else:
            st = [(abs(v), k, v) for k, v in (it.get("stats") or {}).items() if isinstance(v, (int, float)) and v]
            st.sort(reverse=True)
            if st:
                detail = ", ".join(f"{hnum(v)} {stat_label(k)}" for _, k, v in st[:2])
        tail = None
        for r in it.get("requirements") or []:
            tail = self.req_text(r)
            if tail:
                break
        if not tail:
            if self.sold_by.get(iid):
                tail = f"Sold by {self.sold_by[iid][0]}"
            elif self.dropped_by.get(iid):
                tail = self.dropped_text(iid)
            elif iid in self.forged:
                tail = "Made in the Dwarven Forge"
        if not head and not detail and not tail and it.get("npc_sell_price"):
            price = int(it["npc_sell_price"])
            tail = f"Sells to NPCs for {price:,} coin{'' if price == 1 else 's'}"
        return " · ".join(x for x in [head, detail, tail] if x)

    def ent(self, iid):
        iid = (iid or "").split(":")[0]
        if iid in self.cache:
            return self.cache[iid]
        n = self.name(iid)
        e = None
        if n and not BAD_NAME.search(n) and not self.placeholder(iid):
            e = ent("item", n, base=self.base(iid))
            if e is not None:
                e.owned = max(e.owned, self.owned_fame(iid))
                add_alias(e, self.id_alias.get(iid))
                f = self.fact(iid)
                # Several ids can share one name (minion tiers, starred or Kuudra copies, reissues).
                # Whatever order they are looked up in, keep the same fact: an id named exactly
                # this, then a real fact over "sells to NPCs", then the most detail, the lowest
                # rarity and the lowest tier. A fact a generator gave explicitly stays.
                if f and (not e.fact or e.fact_rank is not None):
                    it = self.it(iid)
                    tier = it.get("tier") or "COMMON"
                    r = (clean(it.get("name") or n) != n, f.startswith("Sells to NPCs"), -len(f.split(" · ")),
                         RARITIES.index(tier) if tier in RARITIES else 99, int(it.get("generator_tier") or 0), -len(f), f)
                    if e.fact_rank is None or r < e.fact_rank:
                        e.fact, e.fact_rank = f, r
        self.cache[iid] = e
        return e


# ============================================================== generators
def gen_item_categories(I):
    S = I.S
    bycat = collections.defaultdict(list)
    for iid, it in S.items.items():
        if it.get("category"):
            bycat[it["category"]].append(iid)
    for cat, label in CAT_SINGULAR.items():
        ids = bycat.get(cat, [])
        note = {
            "SWORD": "(katanas, daggers and scythes count)", "ACCESSORY": "(talismans, rings, artifacts, relics…)",
            "WAND": "(category WAND on the item)", "DEPLOYABLE": "(power orbs, flares and the like)",
            "PET_ITEM": "(the items you hold on a pet)", "SACK": "(any size)",
        }.get(cat)
        add_q(f"cat.{cat}", f"Name {a_an(label)} {label}", CAT_TOPIC.get(cat, "Items"), "itemcat",
              [I.ent(i) for i in ids], note=note, dom="item")
    # categories whose names make better answers without their prefix
    for cat, prefix, prompt, topic in [
        ("TRAVEL_SCROLL", r"^(?:Dusty )?Travel Scroll to ", "Name a place you can buy a Travel Scroll to", "Places"),
        ("PORTAL", r"^Portal to ", "Name a portal you can put on your Private Island", "Places"),
    ]:
        ents = []
        for iid in bycat.get(cat, []):
            dest = re.sub(prefix, "", clean(S.items[iid]["name"]))
            dest = dest[:1].upper() + dest[1:]
            ents.append(ent("misc", dest, fact=clean(S.items[iid]["name"]), base=I.base(iid) + 20))
        add_q(f"cat.{cat}", prompt, topic, "itemcat", ents)
    add_q("cat.MUTATION", "Name a Garden crop mutation", "Garden", "garden",
          [mutation_ent(I, i) for i in bycat.get("MUTATION", [])], note="(the plants you grow from crop mutations)")
    add_q("cat.GARDEN_CHIP", "Name a Garden chip", "Garden", "garden", [I.ent(i) for i in bycat.get("GARDEN_CHIP", [])])
    add_q("cat.FISHING_ROD_PART", "Name a fishing rod part", "Fishing", "itemcat",
          [I.ent(i) for i in bycat.get("FISHING_ROD_PART", [])], note="(hooks, lines and sinkers)")
    mythic = [i for i, it in S.items.items() if it.get("tier") == "MYTHIC"]
    add_q("rar.MYTHIC.any", "Name a MYTHIC item", "Items", "rarity", [I.ent(i) for i in mythic],
          note="(base rarity, before recombobulating)")


def mutation_ent(I, iid):
    e = I.ent(iid)
    it = I.it(iid)
    if e is not None and it.get("description"):
        e.fact = "Garden mutation · " + clean(it["description"])[:120]
    return e


def gen_rarity_category(I):
    combos = collections.defaultdict(list)
    for iid, it in I.S.items.items():
        if it.get("category") in CAT_SINGULAR and it.get("tier") in RARITIES:
            combos[(it["tier"], it["category"])].append(iid)
    for (tier, cat), ids in sorted(combos.items()):
        label = CAT_SINGULAR[cat]
        if len(ids) < 8:
            continue
        add_q(f"rar.{tier}.{cat}", f"Name {a_an(tier)} {tier} {label}", CAT_TOPIC.get(cat, "Items"), "rarity",
              [I.ent(i) for i in ids], note="(base rarity, before recombobulating)", dom="item")


WEAPON_CATS = {"SWORD", "BOW", "WAND", "LONGSWORD"}
STAT_CAT_PAIRS = ["SWORD", "BOW", "HELMET", "CHESTPLATE", "LEGGINGS", "BOOTS", "ACCESSORY", "NECKLACE",
                  "CLOAK", "BELT", "GLOVES", "BRACELET", "FISHING_ROD", "PICKAXE", "DRILL", "WAND"]
STAT_FOR_CATS = ["INTELLIGENCE", "CRITICAL_DAMAGE", "CRITICAL_CHANCE", "WALK_SPEED", "FEROCITY", "MAGIC_FIND",
                 "SEA_CREATURE_CHANCE", "MINING_FORTUNE", "FARMING_FORTUNE", "TRUE_DEFENSE", "ATTACK_SPEED",
                 "MINING_SPEED", "HEALTH_REGENERATION", "STRENGTH", "HEALTH", "DEFENSE", "FISHING_SPEED"]


def gen_stats(I):
    bystat = collections.defaultdict(set)
    for iid, it in I.S.items.items():
        for k, v in (it.get("stats") or {}).items():
            if isinstance(v, (int, float)) and v > 0:
                bystat[k.upper()].add(iid)
    # A stat also comes from what the tooltip says the item does: Trophy Hunter armor's tiered
    # bonus grants Trophy Fish Chance, a Booster Cookie +10 Magic Find, a drill engine Mining
    # Speed, a bait Sea Creature Chance. Those count too. A prompt's size is still judged on
    # the stat lines alone, so the same prompts are asked.
    base_n = {k: len(v) for k, v in bystat.items()}
    labels = {stat_label(k): k for k in sorted(bystat)} | ITEM_STAT_ALIASES
    how = {}   # (stat, entity key) -> "base" | "ability" | "situational", the best way it gives it
    rank = {"base": 0, "ability": 1, "situational": 2}
    for iid, it in sorted(I.S.items.items()):
        e = I.ent(iid)
        if e is None:
            continue
        for k in bystat:
            if iid in bystat[k]:
                how[(k, e.key)] = "base"
        if iid.startswith("EPOCH_CAKE_"):   # Century Cakes: below
            continue
        for k, sit in item_grants((I.S.neu.get(iid) or {}).get("lore") or [], labels).items():
            w = "situational" if sit else "ability"
            if rank[w] < rank[how.get((k, e.key), "situational")] or (k, e.key) not in how:
                how[(k, e.key)] = w
            bystat[k].add(iid)

    def item_fame(e, st):
        # A side effect few players think of ("+2 Magic Find on Sharks") ranks rarer
        return fame_of(e, "item") * (0.4 if how.get((st, e.key)) == "situational" else 1.0)
    # Century Cakes give a stat for 48 hours when eaten: the Long-Expired Century Cake is +5 Sweep.
    # Each counts for "Name an item that gives <that stat>", next to the items that have it.
    by_label = {stat_label(st).lower(): st for st in bystat}
    cakes = collections.defaultdict(dict)
    for iid in sorted(I.S.items):
        if iid.startswith("EPOCH_CAKE_"):
            lore = " ".join(clean(x) for x in (I.S.neu.get(iid) or {}).get("lore") or [])
            lore = re.sub(r"[\ue000-\uf8ff]", "", lore)   # the stat's icon glyph: "+5\ue023 Sweep"
            m = re.search(r"Eating this cake grants \+([\d.]+) (.+?) for (\d+ \w+)", lore)
            if m and m.group(2).lower() in by_label:
                cakes[by_label[m.group(2).lower()]][iid] = \
                    f"Century Cake · eating it grants +{m.group(1)} {m.group(2)} for {m.group(3)}"
    for stat, ids in sorted(bystat.items()):
        lab = stat_label(stat)
        if stat.startswith("RIFT_"):
            add_q(f"stat.{stat}", f"Name a Rift item that gives {lab}", "Rift", "stat",
                  [I.ent(i) for i in ids], dom="item", max_n=200, fame_fn=lambda e, st=stat: item_fame(e, st))
        elif base_n.get(stat, 0) <= 160:
            es = [I.ent(i) for i in ids]
            for cid, fact in cakes.get(stat, {}).items():
                e = I.ent(cid)
                if e is not None:
                    e.fact, e.fact_rank = fact, None
                    es.append(e)
            note = "(a stat on the item, or from its set bonus, ability or buff)"
            # Few players think of a cake here, whatever it sells for: put it with the rarest sixth
            # of the list, not below everything (it shouldn't be the RNGesus drop every time).
            ck = {I.ent(c).key for c in cakes.get(stat, {}) if I.ent(c) is not None}
            low = sorted(fame_of(e, "item") for e in es if e is not None and e.key not in ck)
            cake_f = low[len(low) // 6] if low else 15.0
            add_q(f"stat.{stat}", f"Name an item that gives {lab}", "Items", "stat", es, note=note, dom="item",
                  fame_fn=lambda e, ck=ck, cf=cake_f, st=stat: cf if e.key in ck else item_fame(e, st))
    for stat in STAT_FOR_CATS:
        for cat in STAT_CAT_PAIRS:
            ids = [i for i in bystat.get(stat, ()) if I.it(i).get("category") == cat]
            n = sum(1 for i in ids if how.get((stat, I.ent(i).key if I.ent(i) else None)) == "base")
            if 8 <= n <= 120 and n < 0.9 * sum(1 for x in I.S.items.values() if x.get("category") == cat):
                label = CAT_SINGULAR[cat]
                add_q(f"stat.{stat}.{cat}", f"Name {a_an(label)} {label} that gives {stat_label(stat)}",
                      CAT_TOPIC.get(cat, "Items"), "statcat", [I.ent(i) for i in ids], dom="item",
                      fame_fn=lambda e, st=stat: item_fame(e, st))


SLAYER_NAMES = {"zombie": "Zombie", "spider": "Spider", "wolf": "Wolf", "enderman": "Enderman",
                "blaze": "Blaze", "vampire": "Vampire"}


def gen_requirements(I):
    groups = collections.defaultdict(set)
    for iid, it in I.S.items.items():
        for r in it.get("requirements") or []:
            t = r.get("type")
            if t == "SKILL" and r.get("skill") != "SOCIAL":
                groups[("SKILL", r.get("skill"))].add(iid)
            elif t == "SLAYER":
                groups[("SLAYER", r.get("slayer_boss_type"))].add(iid)
            elif t in ("DUNGEON_SKILL", "DUNGEON_TIER", "KUUDRA_COMPLETION", "GARDEN_LEVEL",
                       "HEART_OF_THE_MOUNTAIN", "CRIMSON_ISLE_REPUTATION", "TROPHY_FISHING"):
                groups[(t, None)].add(iid)
    text = {
        "DUNGEON_SKILL": ("Name an item that requires a Catacombs level", "Dungeons"),
        "DUNGEON_TIER": ("Name an item that requires a Catacombs floor completion", "Dungeons"),
        "KUUDRA_COMPLETION": ("Name an item that requires a Kuudra completion", "Crimson Isle"),
        "GARDEN_LEVEL": ("Name an item that requires a Garden level", "Garden"),
        "HEART_OF_THE_MOUNTAIN": ("Name an item that requires a Heart of the Mountain tier", "Mining"),
        "CRIMSON_ISLE_REPUTATION": ("Name an item that requires Crimson Isle reputation", "Crimson Isle"),
        "TROPHY_FISHING": ("Name an item that requires Trophy Fishing progress", "Fishing"),
        "COLLECTION": ("Name an item locked behind a collection tier requirement", "Items"),
    }
    for (t, sub), ids in sorted(groups.items(), key=lambda x: (x[0][0], str(x[0][1]))):
        ents = [I.ent(i) for i in ids]
        if t == "SKILL":
            skill = title_id(sub)
            add_q(f"req.skill.{sub}", f"Name an item with a {skill} skill requirement", SKILL_TOPIC.get(skill, "Items"),
                  "req", ents, dom="item")
        elif t == "SLAYER":
            boss = SLAYER_NAMES.get(sub, title_id(sub))
            add_q(f"req.slayer.{sub}", f"Name an item that requires {boss} Slayer levels", "Slayer", "req", ents, dom="item")
        else:
            p, topic = text[t]
            add_q(f"req.{t.lower()}", p, topic, "req", ents, dom="item")


SKILL_TOPIC = {"Farming": "Farming", "Mining": "Mining", "Combat": "Combat", "Foraging": "Foraging",
               "Fishing": "Fishing", "Enchanting": "Enchanting", "Alchemy": "Items", "Taming": "Pets",
               "Carpentry": "Items", "Runecrafting": "Items", "Hunting": "Hunting", "Social": "Items"}


GEM_COST = re.compile(r"^(?:ROUGH|FLAWED|FINE|FLAWLESS|PERFECT)_([A-Z]+)_GEM$")
GEM_TOPIC = {"JADE": "Mining", "AMBER": "Mining", "TOPAZ": "Mining", "MINING": "Mining", "CITRINE": "Foraging",
             "PERIDOT": "Farming", "AQUAMARINE": "Fishing", "UNIVERSAL": "Items"}


def or_list(xs):
    xs = list(xs)
    return xs[0] if len(xs) == 1 else ", ".join(xs[:-1]) + " or " + xs[-1]


def gem_slot_rules(items, gem_types):
    """Which gems each shared slot type (Combat, Defensive, Mining...) takes.

    Hypixel's data names only the slot type. The gems a slot costs to unlock are gems it takes,
    so they are the safe list; a Universal slot takes every gem.
    """
    takes = collections.defaultdict(set)
    for it in items.values():
        for s in it.get("gemstone_slots") or []:
            t = s.get("slot_type")
            if not t or t in gem_types:
                continue
            for c in s.get("costs") or []:
                m = GEM_COST.match(c.get("item_id") or "")
                if m and m.group(1) in gem_types:
                    takes[t].add(m.group(1))
    takes["UNIVERSAL"] = set(gem_types)
    return takes


def gen_essence_gems(I):
    ess = collections.defaultdict(set)
    gems = collections.defaultdict(set)
    gem_info = I.S.nc("gemstones.json").get("gemstoneTypes", {})
    takes = gem_slot_rules(I.S.items, set(gem_info))
    dungeon, dweapons, rift = set(), set(), set()
    for iid, it in I.S.items.items():
        for lvl in it.get("upgrade_costs") or []:
            for c in lvl:
                if c.get("type") == "ESSENCE" and c.get("essence_type"):
                    ess[c["essence_type"]].add(iid)
        for g in it.get("gemstone_slots") or []:
            if g.get("slot_type"):
                gems[g["slot_type"]].add(iid)
        if it.get("dungeon_item") and not iid.startswith("STARRED_"):
            dungeon.add(iid)
            if it.get("category") in WEAPON_CATS:
                dweapons.add(iid)
        if it.get("origin") == "RIFT":
            rift.add(iid)
    for e_type, ids in sorted(ess.items()):
        topic = {"WITHER": "Dungeons", "UNDEAD": "Dungeons", "CRIMSON": "Crimson Isle", "DRAGON": "Combat",
                 "SPIDER": "Combat", "ICE": "Events", "GOLD": "Mining", "DIAMOND": "Mining"}.get(e_type, "Items")
        add_q(f"ess.{e_type}", f"Name an item you can upgrade with {title_id(e_type)} Essence", topic, "essence",
              [I.ent(i) for i in ids], note="(stars or upgrades paid in that essence)", dom="item")
    for g, ids in sorted(gems.items()):
        if g in ("CHISEL",):
            continue
        lab = title_id(g)
        note = None
        if g in gem_info:
            # Only slots of the gem's own type count, as the tooltip marks them. Say so: a Ruby
            # also fits a Combat slot, and any gem fits a Universal one.
            other = sorted(title_id(t) for t, gs in takes.items() if g in gs)
            stat = gem_info[g].get("statName")
            note = "; ".join(x for x in [f"{stat} gem" if stat else "",
                                         f"only {lab} slots count, not {or_list(other)} slots" if other else ""] if x)
        add_q(f"gem.{g}", f"Name an item with {a_an(lab)} {lab} gemstone slot", GEM_TOPIC.get(g, "Combat"), "gemslot",
              [I.ent(i) for i in ids], note=f"({note})" if note else None, dom="item")
    add_q("dng.items", "Name a Dungeon item", "Dungeons", "dungeon", [I.ent(i) for i in dungeon],
          note="(anything that gets dungeon stats in the Catacombs)", dom="item")
    add_q("dng.weapons", "Name a Dungeon weapon", "Dungeons", "dungeon", [I.ent(i) for i in dweapons], dom="item")
    add_q("rift.items", "Name an item from the Rift", "Rift", "rift", [I.ent(i) for i in rift], dom="item")


ARMOR_CATS = {"HELMET", "CHESTPLATE", "LEGGINGS", "BOOTS"}
PIECE_SUFFIX = re.compile(r"^(.+?)_(HELMET|CHESTPLATE|LEGGINGS|BOOTS|HAT|HOOD|MASK|CAP|TUNIC|PANTS|SHOES|"
                          r"SLIPPERS|JACKET|TROUSERS|OXFORDS|SHIRT|TRUNKS|FLIPPERS|HEAD|CROWN|GALOSHES|SNEAKERS)$")


def common_words(names, from_end=False):
    lists = [n.split() for n in names]
    if from_end:
        lists = [lst[::-1] for lst in lists]
    out = []
    for ws in zip(*lists):
        if all(w == ws[0] for w in ws):
            out.append(ws[0])
        else:
            break
    return out[::-1] if from_end else out


def armor_sets(I):
    S = I.S
    sets = {}
    museum = S.nc("museum.json").get("sets_to_items", {})
    for sid, ids in museum.items():
        ps = [i for i in ids if I.it(i).get("category") in ARMOR_CATS]
        if ps:
            sets[sid] = ps
    covered = {i for ps in sets.values() for i in ps}
    for iid, it in S.items.items():
        if it.get("category") in ARMOR_CATS and iid not in covered and not iid.startswith("STARRED_"):
            m = PIECE_SUFFIX.match(iid)
            if m:
                sets.setdefault(m.group(1), []).append(iid)
    out = {}
    for sid, ps in sets.items():
        ps = sorted(set(ps))
        if len(ps) < 3:
            continue
        names = [clean(I.it(i).get("name")) for i in ps]
        pre = common_words(names)
        if pre:
            nm = " ".join(pre)
            if not re.search(r"\b(Armor|Suit|Tuxedo|Set|Outfit|Garb)\b", nm):
                nm += " Armor"
        else:
            suf = common_words(names, from_end=True)
            if not suf or suf[0] not in ("of",):
                continue
            nm = "Armor " + " ".join(suf)
        nm = re.sub(r"^(Hot|Burning|Fiery|Infernal) ", "", nm)
        out.setdefault(key(nm), (nm, []))[1].extend(ps)
    result = []
    for k, (nm, ps) in out.items():
        bonus = next((I.setbonus[i] for i in ps if i in I.setbonus), None)
        tier = max((RARITIES.index(I.it(i).get("tier")) for i in ps if I.it(i).get("tier") in RARITIES), default=-1)
        req = next((I.req_text(r) for i in ps for r in (I.it(i).get("requirements") or []) if I.req_text(r)), None)
        fact = " · ".join(x for x in [f"{RARITIES[tier]} armor set" if tier >= 0 else "Armor set",
                                       f"Full Set Bonus: {bonus}" if bonus else None, req] if x)
        refs = sum(I.ref[i] for i in ps)
        e = ent("armorset", nm, fact=fact, base=max(15, min(180, 20 + 12 * math.log2(1 + refs) + 6 * max(tier, 0))))
        if e is not None:
            result.append((e, ps))
            set_fame = fame_of(e, "armorset")
            for i in ps:
                pe = I.ent(i)
                if pe is not None:
                    pe.base = max(pe.base, 0.75 * set_fame)
    return result


def gen_armor(I, sets):
    allsets = [e for e, _ in sets]
    add_q("armor.all", "Name an armor set", "Items", "armor", allsets, dom="armorset")

    def has_stat(ps, keys):
        return any(any(k.upper() in keys for k in (I.it(i).get("stats") or {})) for i in ps)

    groups = [
        ("armor.dungeon", "Name a Dungeon armor set", "Dungeons", lambda ps: any(I.it(i).get("dungeon_item") for i in ps)),
        ("armor.mining", "Name a mining armor set", "Mining", lambda ps: has_stat(ps, {"MINING_SPEED", "MINING_FORTUNE", "BREAKING_POWER", "PRISTINE"})),
        ("armor.farming", "Name a farming armor set", "Farming", lambda ps: has_stat(ps, {"FARMING_FORTUNE"}) or any("fortune" in k.lower() and k.lower().split("_")[0] in ("wheat", "carrot", "potato", "melon", "pumpkin", "cocoa", "cactus") for i in ps for k in (I.it(i).get("stats") or {}))),
        ("armor.fishing", "Name a fishing armor set", "Fishing", lambda ps: has_stat(ps, {"SEA_CREATURE_CHANCE", "FISHING_SPEED", "TROPHY_FISH_CHANCE", "DOUBLE_HOOK_CHANCE"})),
        ("armor.foraging", "Name a foraging armor set", "Foraging", lambda ps: has_stat(ps, {"FORAGING_FORTUNE", "SWEEP"})),
        ("armor.slayer", "Name an armor set that requires Slayer levels", "Slayer", lambda ps: any(r.get("type") == "SLAYER" for i in ps for r in (I.it(i).get("requirements") or []))),
    ]
    for qid, prompt, topic, pred in groups:
        add_q(qid, prompt, topic, "armor", [e for e, ps in sets if pred(ps)], dom="armorset")
    add_q("armor.dragon", "Name a Dragon armor set", "Combat", "armor",
          [e for e, _ in sets if "dragon" in e.key.split()], dom="armorset", min_n=5)
    add_q("setbonus.all", "Name an armor Full Set Bonus", "Items", "ability",
          [ent("setbonus", sb, fact=f"Full Set Bonus of the {I.name(i)}", base=I.base(i) * 0.7)
           for i, sb in I.setbonus.items() if I.name(i)], note="(the named bonus you get for wearing the whole set)")


EXTRA_ABILITIES = {"Wither Impact": ("Hyperion", 650), "Implosion": ("Implosion scroll", 200),
                   "Shadow Warp": ("Shadow Warp scroll", 180), "Wither Shield": ("Wither Shield scroll", 180)}


def gen_abilities(I):
    allab, swordab = [], []
    for iid, ab in I.ability.items():
        n = I.name(iid)
        if not n or I.placeholder(iid):
            continue
        item_e = I.ent(iid)
        base = (fame_of(item_e, "item") if item_e else 30) * 0.75
        e = ent("ability", ab, fact=f"Ability of the {n}", base=base)
        allab.append(e)
        if I.it(iid).get("category") == "SWORD":
            swordab.append(e)
    for ab, (src, f) in EXTRA_ABILITIES.items():
        e = ent("ability", ab, fact=f"Ability of the {src}", base=f)
        allab.append(e)
        swordab.append(e)
    add_q("ability.all", "Name an item ability", "Items", "ability", allab,
          note="(the named ability in an item's tooltip)")
    add_q("ability.sword", "Name a sword ability", "Combat", "ability", swordab)


def gen_shops_drops_craft(I):
    S = I.S
    npc_shop = collections.defaultdict(list)
    npc_island = collections.defaultdict(set)
    for iid, j in S.neu.items():
        dn = clean(j.get("displayname"))
        m = re.match(r"^(.*?)\s*\((?:Rift )?NPC\)$", dn)
        if not m:
            continue
        name = m.group(1).strip()
        if j.get("island"):
            npc_island[name].add(j["island"])
        for r in j.get("recipes") or []:
            if r.get("type") == "npc_shop" and r.get("result"):
                res = r["result"].split(":")[0]
                npc_shop[name].append(res)
                I.sold_by[res].append(name)
    mobs = mob_records(S)
    for m in mobs.values():
        for d in m["drops"]:
            I.dropped_by[d].append(m["name"])
    return npc_shop, npc_island, mobs


NPC_TITLE_WORDS = {"merchant", "shop", "master", "researcher", "hunter", "huntress", "lady", "king", "queen",
                   "keeper", "dealer", "operator", "trader"}


def gen_shop_questions(I, npc_shop, npc_island, areas):
    for npc, ids in sorted(npc_shop.items()):
        ids = list(dict.fromkeys(ids))
        names = [I.name(i) or "" for i in ids]
        tails = collections.Counter(n.split()[-1] for n in names if n)
        if tails and tails.most_common(1)[0][1] >= 0.7 * len(names):
            DROPPED.append((f"shop.{key(npc).replace(' ', '_')}", npc, "all one kind of item"))
            continue
        isl = ", ".join(sorted(areas.get(i, title_id(i)) for i in npc_island.get(npc, ())))
        ents = [I.ent(i) for i in ids]
        # what a shop is known for is often named after its keeper: Rosetta's armor, Anita's Artifact
        own = {w for w in key(npc).split() if len(w) >= 4 and w not in GENERIC and w not in NPC_TITLE_WORDS}
        fame = {e.key: fame_of(e, "item") for e in ents if e}
        top = max(fame.values(), default=0.0)
        for k in fame:
            if own & set(k.split()):
                fame[k] = near_top(fame[k], top, 0.75, 1.0)
        add_q(f"shop.{key(npc).replace(' ', '_')}", f"Name an item sold by {npc}", "NPCs", "shop",
              ents, note=f"({isl})" if isl else None, dom="item", min_n=7,
              subj=subject_fame("npc", npc), fame_fn=lambda e, fame=fame: fame[e.key])


# Words that only say how compacted something is: Omega Enchanted Egg is the next step
# up from Super Enchanted Egg.
CRAFT_TIER_WORDS = {"enchanted", "super", "omega", "compacted", "condensed", "concentrated", "polished",
                    "absolute", "hyper", "mutant", "block"}


def gen_craft(I):
    for ing, results in sorted(I.crafted.items()):
        if ";" in ing or ing.startswith("SKYBLOCK_COIN"):
            continue
        n = I.name(ing)
        if not n or BAD_NAME.search(n):
            continue
        ents = [I.ent(r) for r in results]
        ents = [e for e in ents if e is not None and e.key != key(n)]
        if len({e.key for e in ents}) < 8:
            continue
        ie = I.ent(ing)
        # "crafted with String" -> Enchanted String springs to mind, and so does the next
        # compacted tier: Enchanted Coal Block, Omega Enchanted Egg after Super Enchanted Egg
        obvious = key("Enchanted " + n)
        words = set(key(n).split())
        core = words - CRAFT_TIER_WORDS or words
        fame = {}
        for e in ents:
            fame[e.key] = max(fame.get(e.key, 0.0), fame_of(e, "item"))
        top = max(fame.values())
        for k in fame:
            kw = set(k.split())
            if k == obvious:
                fame[k] = max(fame[k], 260.0, 1.2 * top)
            elif core <= kw <= core | CRAFT_TIER_WORDS:
                fame[k] = max(fame[k], 260.0, top)
        add_q(f"craft.{ing}", f"Name an item crafted with {n}", "Items", "craft", ents,
              note="(it's in the crafting recipe)", dom="item", max_n=400,
              subj=fame_of(ie, "item") if ie else None, fame_fn=lambda e, fame=fame: fame[e.key])
    forged = [I.ent(i) for i in I.forged]
    add_q("forge.all", "Name an item you can make in the Dwarven Forge", "Mining", "forge", forged, dom="item")


MOB_SUFFIX = re.compile(r"^(.*?)\s*\((Monster|BOSS|MINIBOSS|Creature|Sea Creature|Event Monster|"
                        r"Event Creature|Event Sea Creature)\)$")


FLOOR_BOSS = {"1": "Bonzo", "2": "Scarf", "3": "The Professor", "4": "Thorn", "5": "Livid", "6": "Sadan", "7": "Necron"}


def mob_records(S):
    mobs = {}
    for iid, j in S.neu.items():
        m = MOB_SUFFIX.match(clean(j.get("displayname")))
        if not m:
            continue
        name = re.sub(r"^(Revenant Horror|Tarantula Broodfather|Sven Packmaster|Voidgloom Seraph|Inferno Demonlord|"
                      r"Riftstalker Bloodfiend) [IVX]+$", r"\1", m.group(1).strip())
        rec = mobs.setdefault(key(name), dict(name=name, kind=m.group(2), drops=[], level=None, found=None, chest=set()))
        text = " ".join(clean(x) for x in j.get("lore") or [])
        f = re.search(r"(Found (?:in|on|at|around|inside)[^.]*\.)", text)
        if f and not rec["found"]:
            rec["found"] = f.group(1).replace("Dragons's", "Dragon's")
        for r in j.get("recipes") or []:
            if r.get("type") == "drops":
                if r.get("level") and not rec["level"]:
                    rec["level"] = r["level"]
                for d in r.get("drops") or []:
                    if d.get("id"):
                        rec["drops"].append(d["id"].split(":")[0])
    # A boss's drop table leaves out chest loot: Livid Dye (Master Mode 5), the Recombobulator
    # 3000, potato books, the Ultimate enchanted books. The RNG Meter lists (rngscore.json) have
    # every drop the meter can be set to, per floor (F5 and M5 are Livid) and per slayer boss.
    # The wiki's chest tables add Hot Potato Books and Undead and Wither Essence on every floor,
    # and the Watcher's copies of Bonzo, Scarf and Livid drop their boss fragments. (The Thorn
    # Fragment comes from a Spirit Bear, not Thorn.)
    rng = S.nc("rngscore.json")
    extra = [(FLOOR_BOSS.get(f[1:]), sorted(lst)) for f, lst in sorted((rng.get("catacombs") or {}).items())
             if isinstance(lst, dict)]
    extra += [(b, sorted(lst)) for b, lst in sorted((rng.get("slayer") or {}).items()) if isinstance(lst, dict)]
    extra += [(b, ["HOT_POTATO_BOOK", "ESSENCE_UNDEAD", "ESSENCE_WITHER"]) for b in FLOOR_BOSS.values()]
    extra += [(b, [b.upper() + "_FRAGMENT"]) for b in ("Bonzo", "Scarf", "Livid")]
    for boss, ids in extra:
        rec = mobs.get(key(boss or ""))
        for iid in ids if rec is not None else ():
            if iid in S.neu and iid not in rec["drops"]:
                rec["drops"].append(iid)
                rec["chest"].add(iid)
    return mobs


def mob_fact(rec, where=None):
    parts = []
    if rec and rec.get("kind") in ("BOSS", "MINIBOSS"):
        parts.append(rec["kind"].title())
    if rec and rec.get("level"):
        parts.append(f"Lv {rec['level']}")
    if rec and rec.get("found"):
        parts.append(rec["found"])
    elif where:
        parts.append(f"Found in {where}")
    return " · ".join(parts)


# The mobs that fight beside a floor boss have no Bestiary entry either. Names as the official
# wiki's Scarf, The Professor and Thorn pages write them.
DUNGEON_BOSS_ADDS = [(n, 30, "Floor 2 · one of Scarf's undead minions")
                     for n in ("Undead Priest", "Undead Mage", "Undead Warrior", "Undead Archer")] + \
                    [(n, 35, "Floor 3 · one of The Professor's four Guardians")
                     for n in ("Healthy Guardian", "Reinforced Guardian", "Chaos Guardian", "Laser Guardian")] + \
                    [(n, 25, "Floor 4 · a spirit animal summoned in Thorn's boss room")
                     for n in ("Spirit Bull", "Spirit Wolf", "Spirit Bat", "Spirit Rabbit", "Spirit Chicken",
                               "Spirit Sheep")] + \
                    [("Spirit Bear", 40, "Floor 4 · miniboss summoned after enough spirit animals die in "
                                         "Thorn's boss room; drops the Thorn Fragment")]


def gen_mobs(I, mobs, areas):
    S = I.S
    best = S.nc("bestiary.json")
    allm = []
    titles = {
        "dynamic": ("Name a mob that spawns on your Private Island", "Combat"),
        "hub": ("Name a mob found in the Hub", "Combat"),
        "farming_1": ("Name a mob found on the Farming Islands", "Farming"),
        "combat_1": ("Name a mob found in Spider's Den", "Combat"),
        "combat_3": ("Name a mob found in The End", "Combat"),
        "crimson_isle": ("Name a mob found on the Crimson Isle", "Crimson Isle"),
        "mining_2": ("Name a mob found in the Deep Caverns", "Mining"),
        "mining_3": ("Name a mob found in the Dwarven Mines", "Mining"),
        "crystal_hollows": ("Name a mob found in the Crystal Hollows", "Mining"),
        "foraging_1": ("Name a mob found in The Park", "Foraging"),
        "foraging_2": ("Name a creature found in Moonglade Marsh", "Hunting"),
        "foraging_3": ("Name a creature found in Torrhus Canyon", "Hunting"),
        "spooky_festival": ("Name a Spooky Festival mob", "Events"),
        "mythological_creatures": ("Name a Mythological Ritual creature", "Events"),
        "kuudra": ("Name a mob you fight in Kuudra", "Crimson Isle"),
        "catacombs": ("Name a mob found in the Catacombs", "Dungeons"),
        "garden": ("Name a Garden pest", "Garden"),
        "lotus_atoll": ("Name a creature found on the Lotus Atoll", "Hunting"),
        "jerry": ("Name a Jerry you can find hiding", "Events"),
    }
    for gid, grp in best.items():
        if not isinstance(grp, dict) or gid in ("brackets", "bracketSets"):
            continue
        subgroups = [(gid, grp)] if "mobs" in grp else [(f"{gid}.{k}", v) for k, v in grp.items()
                                                         if isinstance(v, dict) and "mobs" in v]
        for sid, sg in subgroups:
            ents = []
            where = clean(sg.get("name")) or title_id(sid)
            for mob in sg["mobs"]:
                nm = clean(mob.get("name"))
                rec = mobs.get(key(nm))
                base = 35 + (40 if rec and rec["kind"] in ("BOSS", "MINIBOSS") else 0)
                e = ent("mob", nm, fact=mob_fact(rec, where), base=base)
                ents.append(e)
            if gid == "fishing":
                continue
            allm.extend(ents)
            if sid in titles and where:
                # The Bestiary groups some mobs elsewhere (Scatha and Worm aren't in its Crystal
                # Hollows list), but each mob's own entry says where it's found.
                have = {e.key for e in ents if e}
                for rec in mobs.values():
                    found = rec.get("found") or ""
                    if key(rec["name"]) not in have and re.search(r"\b" + re.escape(where) + r"\b", found):
                        base = 35 + (40 if rec["kind"] in ("BOSS", "MINIBOSS") else 0)
                        ents.append(ent("mob", rec["name"], fact=mob_fact(rec, where), base=base))
                        have.add(key(rec["name"]))
            if sid == "catacombs":
                # The Bestiary leaves out the floor bosses: Bonzo through Necron, the Wither Lords
                # (Goldor), the Watcher and Sadan's Giants are mobs found in the Catacombs too.
                cur = next(c for c in CURATED if c["id"] == "cur.floor_bosses")
                ents += [ent("mob", n, fact=fact, base=0.6 * f) for n, f, fact in cur["answers"]]
                ents += [ent("mob", n, fact=fact, base=b) for n, b, fact in DUNGEON_BOSS_ADDS]
            if sid in titles:
                p, topic = titles[sid]
                add_q(f"mob.{sid}", p, topic, "mobisland", ents, dom="mob", min_n=4 if sid == "jerry" else 6)
            elif gid == "safari":
                pass
    safari = [e for gid, grp in best.items() if gid == "safari"
              for k, v in grp.items() if isinstance(v, dict) and "mobs" in v
              for e in (ent("mob", clean(m.get("name")), fact=f"Critter Safari ({title_id(k)})", base=30)
                        for m in v["mobs"])]
    add_q("mob.safari", "Name a creature from the Critter Safari", "Hunting", "mobisland", safari, dom="mob")
    add_q("mob.all", "Name a mob from the Bestiary", "Combat", "mobs", allm, dom="mob",
          note="(any mob with a Bestiary entry)")
    bosses = [ent("mob", r["name"], fact=mob_fact(r), base=60) for r in mobs.values() if r["kind"] == "BOSS"]
    minis = [ent("mob", r["name"], fact=mob_fact(r), base=45) for r in mobs.values() if r["kind"] == "MINIBOSS"]
    add_q("mob.bosses", "Name a SkyBlock boss", "Combat", "mobs", bosses, dom="mob", note="(dungeon, slayer or world bosses)")
    add_q("mob.minibosses", "Name a SkyBlock miniboss", "Combat", "mobs", minis, dom="mob")
    word_mobs = collections.Counter(w for r in mobs.values() for w in set(key(r["name"]).split()))
    for k, r in sorted(mobs.items()):
        ids = list(dict.fromkeys(r["drops"]))
        ents = [I.ent(i) for i in ids]
        if len({e.key for e in ents if e}) >= 6:
            what = "a drop from" if r["kind"] in ("BOSS", "MINIBOSS") else "an item dropped by"
            fame = drop_fames(I, r, ids, word_mobs)
            add_q(f"drop.{k.replace(' ', '_')}", f"Name {what} {r['name']}", "Combat", "drops", ents, dom="item",
                  note=f"({r['found'].rstrip('.')})" if r.get("found") else None,
                  subj=subject_fame("mob", r["name"], 40.0 if r["kind"] in ("BOSS", "MINIBOSS") else 25.0),
                  fame_fn=lambda e, fame=fame: fame.get(e.key, fame_of(e, "item")))
    return allm


def near_top(f, top, lo, hi):
    """Lift f into [lo, hi] x top, keeping the order of the answers lifted together
    (exact ties would be shuffled apart at random by add_q)."""
    return f if f >= hi * top else max(f, top * (lo + (hi - lo) * min(f, top) / top))


NO_VALUE_BOOST = re.compile(r"\b(dye|shard|rune|vinyl|exp boost)$")


def drop_fames(I, rec, ids, word_mobs):
    """How players would rank one mob's drops: what they kill it for comes first.

    - Its pet (the Scatha Pet is why people grind Scathas), then drops named after it
      (Great White Shark Tooth, Young Dragon armor). Its Hunting shard counts for less.
    - Valuable drops are the chase (Radioactive Vial, Judgement Core); the most valuable
      one ranks with the best known. Dyes and runes don't count: collectibles, not goals.
    - Loot that many mobs drop (Aquamarine Dye, Enchanted Raw Cod) is rarely what anyone
      thinks of, unless it's a plain Minecraft item (Rotten Flesh, Ender Pearl).
    """
    mob_words = set(key(rec["name"]).split())
    # words that point at this mob and few others: "revenant", "magma", "scatha" (not "skeleton")
    own = {w for w in mob_words if word_mobs[w] <= 5 and len(w) >= 4 and w not in GENERIC}
    base, kinds = {}, {}
    shared = set()   # chest loot from several floors that the boss's own table leaves out
    for iid in ids:
        e = I.ent(iid)
        if e is None:
            continue
        f = fame_of(e, "item")
        # count kinds of mob, not variants: all eight Ender Dragons dropping AOTD is one boss
        n = len({" ".join(key(m).split()[-2:]) for m in I.dropped_by.get(iid.split(":")[0], ())})
        if n > 6 and e.key not in VANILLA_K:
            f *= 6.0 / n
        if iid in rec.get("chest", ()) and n >= 3:
            shared.add(e.key)
        words = set(e.key.split())
        if (iid.split(";")[0] in I.pet_ids and ";" in iid) or e.key.endswith(" pet"):
            kind = "pet"
        elif NO_VALUE_BOOST.search(e.key) and not e.key.endswith(" shard"):
            kind = None
        elif mob_words <= words or own & words:
            kind = "shard" if e.key.endswith(" shard") else "named"
        else:
            kind = None
        if f >= base.get(e.key, (0, 0))[0]:
            base[e.key] = (f, iid)
            kinds[e.key] = kind or kinds.get(e.key)
    if not base:
        return {}
    shared -= {k for k, (f, iid) in base.items() if iid not in rec.get("chest", ())}
    top = max([f for k, (f, _) in base.items() if k not in shared] or [f for f, _ in base.values()])
    # the most valuable drop is what the grinders are after (Radioactive Vial, Judgement Core)
    priced = [(I.price(iid), k) for k, (f, iid) in base.items() if not NO_VALUE_BOOST.search(k) and k not in shared]
    chase = max(priced)[1] if priced and max(priced)[0] >= 5e6 else None
    out = {}
    for k, (f, iid) in base.items():
        if k in shared:
            # Recombobulator 3000, potato books and enchanted books come from every floor's
            # chests: real answers, but never what anyone names first for one boss
            out[k] = min(f, 0.3 * top)
            continue
        kind = kinds.get(k)
        if kind == "pet":
            f = max(f, 1.25 * top)
        elif kind == "named":
            f = near_top(f, top, 0.45, 0.7)
        elif kind == "shard":
            f = max(f, 0.4 * top)
        price = I.price(iid)
        if k == chase:
            f = max(f, top)
        elif price >= 1e6 and not NO_VALUE_BOOST.search(k):
            f = max(f, top * min(0.95, 0.45 + 0.14 * math.log10(price / 1e6)))
        out[k] = f
    return out


SEA_GROUPS = [
    ("sea.water", "Name a sea creature you can fish up in normal water", "Fishing", {"WATER"}, None),
    ("sea.lava", "Name a lava sea creature", "Fishing",
     {"LAVA_CRIMSON_ISLE", "PLHLEGBLAST", "LAVA_HOTSPOT", "MAGMA_FIELDS", "LAVA_PRECURSOR"},
     "(Crimson Isle or Crystal Hollows lava)"),
    ("sea.crimson", "Name a sea creature you can fish up on the Crimson Isle", "Crimson Isle",
     {"LAVA_CRIMSON_ISLE", "PLHLEGBLAST", "LAVA_HOTSPOT"}, None),
    ("sea.hollows", "Name a Crystal Hollows sea creature", "Mining",
     {"WATER_CRYSTAL_HOLLOWS", "MAGMA_FIELDS", "LAVA_PRECURSOR", "GOBLIN_BURROWS", "ABANDONED_QUARRY"}, None),
    ("sea.winter", "Name a winter sea creature", "Events", {"WINTER_ISLAND"}, "(Jerry's Workshop)"),
    ("sea.spooky", "Name a Spooky Festival sea creature", "Events", {"SPOOKY"}, None),
    ("sea.bayou", "Name a Backwater Bayou sea creature", "Fishing", {"BACKWATER_BAYOU"}, None),
    ("sea.galatea", "Name a sea creature from Galatea's waters", "Fishing", {"MOONGLADE_MARSH", "LOTUS_ATOLL"}, "(Moonglade Marsh or the Lotus Atoll)"),
    ("sea.hotspot", "Name a sea creature that only shows up at Hotspots", "Fishing", {"WATER_HOTSPOT", "LAVA_HOTSPOT"}, None),
]


def gen_sea(I):
    data = I.S.sc("SeaCreatures.json")
    bygroup = collections.defaultdict(list)
    allsc = []
    rar = collections.defaultdict(list)
    rbase = {"COMMON": 70, "UNCOMMON": 55, "RARE": 45, "EPIC": 45, "LEGENDARY": 70, "MYTHIC": 90}
    for g, grp in data.items():
        for nm, sc in (grp.get("sea_creatures") or {}).items():
            r = sc.get("rarity", "")
            msg = clean(sc.get("chat_message", ""))
            fact = f"{r.title()} sea creature" + (f" · “{msg}”" if msg else "")
            e = ent("sea", nm, fact=fact, base=rbase.get(r, 40))
            bygroup[g].append(e)
            allsc.append(e)
            rar[r].append(e)
    add_q("sea.all", "Name a sea creature", "Fishing", "sea", allsc, dom="sea")
    for qid, p, topic, groups, note in SEA_GROUPS:
        add_q(qid, p, topic, "sea", [e for g in groups for e in bygroup.get(g, [])], note=note, dom="sea", min_n=5)
    for r in ("LEGENDARY", "MYTHIC", "EPIC", "RARE"):
        add_q(f"sea.rar.{r}", f"Name {a_an(r)} {r} sea creature", "Fishing", "sea", rar.get(r, []), dom="sea", min_n=5)
    tf = I.S.sc("TrophyFish.json")["trophy_fish"]
    add_q("trophy.all", "Name a Trophy Fish", "Crimson Isle", "trophy",
          [ent("trophy", clean(v.get("displayName")), fact=clean(v.get("description")), base=60) for v in tf.values()])
    return allsc


SITUATIONAL = re.compile(r"\b(?:when|while|whilst|against|for|per|on|to|towards|in|during|if|after|near|from|"
                         r"with|at|until|every|each)\b", re.I)
SITUATIONAL_BEFORE = re.compile(r"\b(?:each|every|per|kills?|killing|convert|after|when|while|if|during)\b", re.I)


def block_grants(blocks, labels, explain=False):
    """{stat key: situational?} for the stats that blocks of tooltip text hand out, as the
    tooltip words it: "Quick Reel: Grants +{0} Fishing Speed." labels maps a stat's tooltip name
    ("Fishing Speed", capitalised as tooltips write stats) to its key. A stat that is only
    mentioned doesn't count: "Gain {0} Health for every 10 Defense" gives Health, not Defense;
    "{0}% damage for every million coins" is not the Damage stat; "Damage Reduction" and "Speed
    Cap" are other things. A grant tied to a place, a target, a count or a few seconds ("+{0}
    Magic Find against Winter Sea Creatures") is situational. With explain, each value is
    (situational?, the sentence that granted it)."""
    lab = "|".join(re.escape(l) for l in sorted(labels, key=len, reverse=True))
    num = r"\+?(?:\{\d+\}|\d+(?:\.\d+)?)%?"
    grant = re.compile(r"\b(?i:grants?|gives?|gains?|into)\s+(?:you\s+|it\s+|the wearer\s+|a stack of\s+|a permanent\s+)?" + num + r"\s+(" + lab + r")"
                       r"((?:\s*(?:,\s*and|,|and)\s*(?:" + num + r"\s+)?(?:" + lab + r"))*)"
                       r"(?!\s+(?:Cap|Reduction|Penetration|Multiplier)\b)(\s+\S+)?")
    sit, why = {}, {}
    for b in blocks:
        for sent in re.split(r"(?<=[.!])\s+", b):
            for m in grant.finditer(sent):
                found = [m.group(1)] + re.findall(lab, m.group(2) or "")
                nxt = (m.group(3) or "").strip()
                situational = bool(SITUATIONAL.fullmatch(nxt) or SITUATIONAL_BEFORE.search(sent[:m.start()]))
                for f in found:
                    k = labels.get(f)
                    if k:
                        if k not in why or sit[k] and not situational:
                            why[k] = sent
                        sit[k] = sit.get(k, True) and situational
    return {k: (s, why[k]) for k, s in sit.items()} if explain else sit


def tooltip_text(line):
    """A tooltip line as plain words, without colour codes or the stat icons (private-use glyphs)."""
    return " ".join(re.sub(r"[\ue000-\uf8ff]", "", clean(line)).split())


def ability_grants(lore, labels):
    """The stats a pet's abilities hand out (block_grants). One block per ability: a title is a
    line all in gold ("§6Quick Reel"); a gold word inside a sentence ("§6Festivals§7.") isn't."""
    blocks, cur = [], []
    for line in lore + [""]:
        title = line.startswith("§6") and not line.startswith("§6§l") and "§" not in line[2:]
        t = tooltip_text(line)
        if (title or not t) and cur:
            blocks.append(" ".join(cur))
            cur = []
        if t and not title:
            cur.append(t)
    return block_grants(blocks, labels)


# A section title in an item's tooltip: "Ability: Raging Wind RIGHT CLICK", "Full Set Bonus: Star
# Fisher (0/4)", "Tiered Bonus: Odger's Blessing (0/4)", "Piece Bonus: ...", "Passive: ..."
ITEM_SECTION = re.compile(r"^(?:[A-Z][\w'-]*\s+){0,3}(?:Ability|Bonus|Passive|Buff)\b[^:.]{0,40}:")
# Tooltips name some stats differently from the stat list: Trophy Hunter armor's Odger's Blessing
# "Grants +10 Trophy Chance", the Young Dragon set "+70 Walk Speed".
ITEM_STAT_ALIASES = {"Trophy Chance": "TROPHY_FISH_CHANCE", "Walk Speed": "WALK_SPEED",
                     "Attack Speed": "ATTACK_SPEED", "Critical Damage": "CRITICAL_DAMAGE",
                     "Critical Chance": "CRITICAL_CHANCE", "Health Regeneration": "HEALTH_REGENERATION",
                     "Ability Damage": "WEAPON_ABILITY_DAMAGE"}


TAKES_AWAY = re.compile(r"\b(?i:halves|reduces?|removes?|loses?|costs?|consumes?|by)\b(?:\s+your)?\s*$")


def item_grants(lore, labels, explain=False):
    """The stats an item hands out beyond its stat lines (block_grants): a set bonus (Trophy
    Hunter armor's "Odger's Blessing: Grants +10 Trophy Chance"), an ability ("Gain +100
    Strength for 10s"), an upgrade or a consumable's buff. Sections split at blank lines and at
    section titles; a title stands alone, so its words don't read as part of the grant.
    Many tooltips list the stats instead, one per line under a heading: the Booster Cookie's
    "Consume to gain the Cookie Buff for 4 days: ‣ +10 Magic Find", a drill engine's "+600
    Mining Speed", a power stone's "At 250 Accessory Power: +115.7 Crit Damage", Froggles'
    "When fishing in Wormholes: +5 Trophy Chance". A line like that grants its stat (stat lines
    read "Health: +100", so they never start with a number); a heading or tail that sets a
    condition ("when", "while", "against Endermen") makes it situational."""
    blocks, cur = [], []
    for line in lore + [""]:
        t = tooltip_text(line)
        title = bool(ITEM_SECTION.match(t))
        if (title or not t) and cur:
            blocks.append(cur)
            cur = []
        if title:
            blocks.append([t])
        elif t:
            cur.append(t)
    out = block_grants([" ".join(b) for b in blocks], labels, explain=True)
    lab = "|".join(re.escape(l) for l in sorted(labels, key=len, reverse=True))
    listed = re.compile(r"^(?:[‣•⁍➜-]\s*)?\+\d+(?:\.\d+)?%?\s+(" + lab + r")\b"
                        r"(?!\s+(?:Cap|Reduction|Penetration|Multiplier)\b)\W*(\w*)")
    for b in blocks:
        for n, line in enumerate(b):
            m = listed.match(line)
            k = labels.get(m.group(1)) if m else None
            if not k:
                continue
            head = " ".join(x for x in b[:n] if not listed.match(x))
            if TAKES_AWAY.search(head):   # Warden Helmet: "Halves your +25 Speed"
                continue
            situational = bool(SITUATIONAL_BEFORE.search(head) or SITUATIONAL.fullmatch(m.group(2) or "-"))
            if k not in out or out[k][0] and not situational:
                out[k] = (situational, (head + " " + line).strip())
    return out if explain else {k: v[0] for k, v in out.items()}


def gen_pets(I):
    S = I.S
    pets = {}
    petnums = S.nc("petnums.json")
    for iid, j in S.neu.items():
        if ";" not in iid:
            continue
        base, r = iid.split(";", 1)
        if base not in I.pet_ids or not r.isdigit():
            continue
        dn = re.sub(r"^\[Lvl \{LVL\}\]\s*", "", clean(j.get("displayname")))
        if not dn or BAD_NAME.search(dn):
            continue
        lore = j.get("lore") or []
        ptype = clean(lore[0]).replace(" Pet", "") if lore and clean(lore[0]).endswith(" Pet") else title_id(I.pet_type.get(base, ""))
        ability = None
        for line in lore[2:]:
            if line.startswith("§6") and not line.startswith("§6§l") and ":" not in line and "{" not in line:
                ability = clean(line)
                break
        p = pets.setdefault(base, dict(name=I.pet_display.get(base, dn), type=ptype, maxr=-1, ability=None, lore=[]))
        p["maxr"] = max(p["maxr"], int(r))
        p["ability"] = p["ability"] or ability
        if int(r) <= 5:
            p["lore"].append(lore)
    # NEU numbers pet rarities 0-8; above MYTHIC the numbers aren't reliable, so leave them out
    rnames = ["COMMON", "UNCOMMON", "RARE", "EPIC", "LEGENDARY", "MYTHIC"]
    ents_all = []
    bytype = collections.defaultdict(list)
    bymax = collections.defaultdict(list)
    bystat = collections.defaultdict(list)
    # Stat names as pet tooltips write them, onto the keys the base stats use ("Speed" is SPEED)
    keys = {k.upper() for rr in petnums.values() if isinstance(rr, dict) for lv in rr.values()
            if isinstance(lv, dict) for v in lv.values() if isinstance(v, dict) for k in (v.get("statNums") or {})}
    labels = {stat_label(k): k for k in sorted(set(STAT_LABEL) | keys) if k not in keys}
    labels.update({stat_label(k): k for k in sorted(keys)})
    how = {}   # (stat, pet key) -> "base" | "ability" | "situational"
    for pid, p in pets.items():
        top = rnames[p["maxr"]] if 0 <= p["maxr"] < len(rnames) else "?"
        fact = " · ".join(x for x in [f"{p['type']} pet" if p["type"] else "Pet", f"up to {top}" if top != "?" else None,
                                       f"Perk: {p['ability']}" if p["ability"] else None] if x)
        e = ent("pet", p["name"], fact=fact, base=55)
        if e is None:
            continue
        e.owned = max(e.owned, I.owned_fame(f"{pid};4"))
        ents_all.append(e)
        if p["type"]:
            bytype[p["type"]].append(e)
        bymax[top].append(e)
        stats = set()
        for rr in (petnums.get(pid) or {}).values():
            for lv in (rr.values() if isinstance(rr, dict) else ()):
                if isinstance(lv, dict):
                    stats.update((lv.get("statNums") or {}).keys())
        for st in stats:
            bystat[st.upper()].append(e)
            how[(st.upper(), e.key)] = "base"
        grants = {}
        for lore in p["lore"]:
            for k, sit in ability_grants(lore, labels).items():
                grants[k] = grants.get(k, True) and sit
        for k, sit in grants.items():
            if (k, e.key) not in how:
                bystat[k].append(e)
                how[(k, e.key)] = "situational" if sit else "ability"
    add_q("pet.all", "Name a pet", "Pets", "pet", ents_all, dom="pet")
    for t, es in sorted(bytype.items()):
        add_q(f"pet.type.{t}", f"Name {a_an(t)} {t} pet", "Pets", "pettype", es, dom="pet",
              note="(the skill shown under the pet's name)")
    for r in ("MYTHIC", "LEGENDARY", "EPIC"):
        add_q(f"pet.max.{r}", f"Name a pet whose highest rarity is {r}", "Pets", "petrar", bymax.get(r, []), dom="pet")
    for st, es in sorted(bystat.items()):
        if 6 <= len(es) <= 80:
            # A pet everyone knows still comes to few minds for a side effect of one ability
            # ("Baby Yeti" for Magic Find against Winter Sea Creatures).
            add_q(f"pet.stat.{st}", f"Name a pet that gives {stat_label(st)}", "Pets", "petstat", es, dom="pet",
                  note="(as a stat or from one of its abilities)",
                  fame_fn=lambda e, st=st: fame_of(e, "pet") * (0.4 if how.get((st, e.key)) == "situational" else 1.0))
    return ents_all


ENCHANT_GROUPS = [
    ("SWORD", "sword"), ("BOW", "bow"), ("FISHING ROD", "fishing rod"), ("PICKAXE", "pickaxe"),
    ("FARMING_TOOL", "farming tool"), ("HELMET", "helmet"), ("CHESTPLATE", "chestplate"),
    ("LEGGINGS", "leggings"), ("BOOTS", "boots"), ("AXE", "axe"),
]


ENCHANT_WHERE = ["sword", "bow", "helmet", "chestplate", "leggings", "boots", "pickaxe", "drill", "axe",
                 "hoe", "farming tool", "shovel", "fishing rod", "fishing weapon", "longsword", "gauntlet"]


def gen_enchants(I):
    S = I.S
    sh = S.sc("Enchants.json")
    info = {}
    for group, d in sh.items():
        for lore, v in d.items():
            info[v.get("nbtName", lore).lower()] = (v.get("loreName") or title_id(lore), v.get("maxLevel"), group)
    neu = S.nc("enchants.json")["enchants"]
    types = collections.defaultdict(set)
    for t, ids in neu.items():
        for i in ids:
            types[i.lower()].add(t)
    # SkyHanni and NEU sometimes use different ids for one enchantment (looting_new / looting,
    # ultimate_reiterate / ultimate_duplex): fold NEU's id onto the entry with the same name.
    rows, by_name, home = {}, {}, {}
    for nbt in sorted(info):
        nm, mx, group = info[nbt]
        rows[nbt] = [nm, mx, group, set(types.get(nbt, ()))]
        by_name.setdefault(key(nm), nbt)
    for nbt in sorted(types):
        if nbt in rows:
            continue
        nm = title_id(nbt.replace("ultimate_", ""))
        h = by_name.get(key(nm))
        if h is not None:
            rows[h][3] |= types[nbt]
            home[nbt] = h
        else:
            rows[nbt] = [nm, None, "ULTIMATE" if nbt.startswith("ultimate_") else "NORMAL", set(types[nbt])]
            by_name.setdefault(key(nm), nbt)
    ents = {}
    for nbt, (nm, mx, group, ts) in rows.items():
        where = sorted({t.replace("_", " ").lower() for t in ts},
                       key=lambda w: (ENCHANT_WHERE.index(w) if w in ENCHANT_WHERE else len(ENCHANT_WHERE), w))
        fact = " · ".join(x for x in ["Ultimate enchantment" if group == "ULTIMATE" else
                                       "Stacking enchantment" if group == "STACKING" else "Enchantment",
                                       f"max level {mx}" if mx else None,
                                       ("for " + ", ".join(where[:3]) + (" and more" if len(where) > 3 else ""))
                                       if where else None] if x)
        e = ent("enchant", nm, fact=fact, base=60 if group == "ULTIMATE" else 40)
        if e is not None:
            ents[nbt] = (e, group)
    for nbt, h in home.items():
        if h in ents:
            ents[nbt] = ents[h]
    add_q("ench.all", "Name an enchantment", "Enchanting", "enchant", [e for e, _ in ents.values()], dom="enchant")
    add_q("ench.ultimate", "Name an Ultimate enchantment", "Enchanting", "enchant",
          [e for e, g in ents.values() if g == "ULTIMATE"], dom="enchant")
    add_q("ench.stacking", "Name a stacking enchantment", "Enchanting", "enchant",
          [e for e, g in ents.values() if g == "STACKING"], dom="enchant", min_n=5,
          note="(gets stronger as you use the item)")
    for t, lab in ENCHANT_GROUPS:
        ids = {i for i, ts in types.items() if t in ts or (t == "PICKAXE" and "DRILL" in ts)
               or (t == "FARMING_TOOL" and "FARMING TOOL" in ts)}
        add_q(f"ench.type.{t.replace(' ', '_')}", f"Name {a_an(lab)} {lab} enchantment", "Enchanting", "enchtype",
              [ents[i][0] for i in ids if i in ents], dom="enchant")
    armor = {i for i, ts in types.items() if ts & {"HELMET", "CHESTPLATE", "LEGGINGS", "BOOTS"}}
    add_q("ench.armor", "Name an armor enchantment", "Enchanting", "enchtype",
          [ents[i][0] for i in armor if i in ents], dom="enchant")
    return [e for e, _ in ents.values()]


REFORGE_BUCKET = {"SWORD": ["sword"], "SWORD/ROD": ["sword", "rod"], "ROD": ["rod"], "BOW": ["bow"],
                  "ARMOR": ["armor"], "HELMET": ["armor"], "CHESTPLATE": ["armor"], "EQUIPMENT": ["equipment"],
                  "CLOAK": ["equipment"], "BELT": ["equipment"], "PICKAXE": ["pickaxe"], "AXE": ["axe"],
                  "FARMING_TOOL": ["farming tool"], "VACUUM": ["vacuum"]}


def gen_reforges(I):
    S = I.S
    buckets = collections.defaultdict(list)
    stone_ents, all_ents = [], []
    for name, r in S.nc("reforges.json").items():
        t = r.get("itemTypes")
        e = ent("reforge", r.get("reforgeName") or name,
                fact=f"Blacksmith reforge for {str(t).replace('_', ' ').lower()}" if isinstance(t, str) else "Blacksmith reforge",
                base=40)
        all_ents.append(e)
        for b in REFORGE_BUCKET.get(t, []) if isinstance(t, str) else []:
            buckets[b].append(e)
    for sid, r in S.nc("reforgestones.json").items():
        stone = I.name(r.get("internalName") or sid) or title_id(sid)
        t = r.get("itemTypes")
        e = ent("reforge", r.get("reforgeName") or title_id(sid), fact=f"Applied with the {stone} reforge stone", base=40)
        all_ents.append(e)
        stone_ents.append(e)
        for b in REFORGE_BUCKET.get(t, []) if isinstance(t, str) else []:
            buckets[b].append(e)
    add_q("ref.all", "Name a reforge", "Items", "reforge", all_ents, dom="reforge")
    add_q("ref.stone", "Name a reforge that comes from a reforge stone", "Items", "reforge", stone_ents, dom="reforge")
    for b, es in sorted(buckets.items()):
        lab = "fishing rod" if b == "rod" else b
        add_q(f"ref.{b.replace(' ', '_')}", f"Name {a_an(lab)} {lab} reforge", "Items", "reftype", es, dom="reforge")


def gen_collections_minions_skills(I):
    S = I.S
    allc, minions = [], {}
    for cat, cd in S.collections.items():
        cname = clean(cd.get("name")) or title_id(cat)
        ents = []
        for cid, c in (cd.get("items") or {}).items():
            e = ent("collection", clean(c.get("name")), fact=f"{cname} collection · {c.get('maxTiers')} tiers", base=40)
            ents.append(e)
            allc.append(e)
            for t in c.get("tiers") or []:
                for u in t.get("unlocks") or []:
                    m = re.match(r"^(.*?) Minion Recipes?$", clean(u))
                    if m:
                        minions.setdefault(key(m.group(1)), (m.group(1) + " Minion", cname, clean(c.get("name"))))
        add_q(f"coll.{cat}", f"Name {a_an(cname)} {cname} collection", SKILL_TOPIC.get(cname, "Items"), "collection",
              ents, dom="collection", min_n=5)
    add_q("coll.all", "Name a collection", "Items", "collection", allc, dom="collection")
    tiers = collections.defaultdict(int)
    for iid, it in S.items.items():
        if it.get("generator"):
            nm = I.canon[iid]
            tiers[nm] = max(tiers[nm], int(it.get("generator_tier") or 0))
    byskill = collections.defaultdict(list)
    allm = []
    for nm, mx in tiers.items():
        k = key(nm.replace(" Minion", ""))
        cname, coll = (minions[k][1], minions[k][2]) if k in minions else (None, None)
        fact = " · ".join(x for x in [f"Max tier {ROMAN[mx] if mx < len(ROMAN) else mx}",
                                       f"unlocked from the {coll} collection" if coll else None] if x)
        e = ent("minion", nm, fact=fact, base=50)
        allm.append(e)
        if cname:
            byskill[cname].append(e)
    add_q("minion.all", "Name a minion", "Items", "minion", allm, dom="minion")
    for cname, es in sorted(byskill.items()):
        add_q(f"minion.{cname}", f"Name {a_an(cname)} {cname} minion", SKILL_TOPIC.get(cname, "Items"), "minion", es,
              dom="minion", note="(unlocked from that skill's collections)")
    skills = [ent("skill", clean(s.get("name")), fact=f"Max level {s.get('maxLevel')} · " + clean(s.get("description")), base=60)
              for s in S.skills.values()]
    add_q("skill.all", "Name a SkyBlock skill", "Items", "skill", skills, dom="skill")


GRAPH_ISLANDS = {
    "HUB": "the Hub", "THE_PARK": "the Park", "SPIDER_DEN": "Spider's Den", "THE_END": "The End",
    "CRIMSON_ISLE": "the Crimson Isle", "GOLD_MINES": "the Gold Mine", "DEEP_CAVERNS": "the Deep Caverns",
    "DWARVEN_MINES": "the Dwarven Mines", "CRYSTAL_HOLLOWS": "the Crystal Hollows",
    "THE_FARMING_ISLANDS": "the Farming Islands", "WINTER": "Jerry's Workshop", "DUNGEON_HUB": "the Dungeon Hub",
    "THE_RIFT": "the Rift", "GALATEA": "Galatea", "BACKWATER_BAYOU": "the Backwater Bayou",
    "GLACITE_TUNNELS": "the Glacite Tunnels", "LOTUS_ATOLL": "the Lotus Atoll", "TORRHUS_CANYON": "Torrhus Canyon",
}
ISLAND_TOPIC = {"the Hub": "Places", "the Crimson Isle": "Crimson Isle", "the Rift": "Rift",
                "the Dwarven Mines": "Mining", "the Crystal Hollows": "Mining", "the Glacite Tunnels": "Mining",
                "Galatea": "Foraging", "the Park": "Foraging", "Torrhus Canyon": "Foraging"}


def gen_places(I, npc_island, areas):
    S = I.S
    d = os.path.join(S.sh_dir, "constants", "island_graphs")
    allareas = []
    for f in sorted(os.listdir(d)):
        isl = GRAPH_ISLANDS.get(f[:-5])
        if not isl:
            continue
        names = set()
        for node in S.sc("island_graphs", f).values():
            tags = node.get("Tags") or []
            nm = clean(node.get("Name"))
            if nm and ("area" in tags or "small_area" in tags) and not re.fullmatch(r"[A-Z_]+", nm):
                names.add(nm)
        ents = [ent("area", n, fact=f"Area of {isl}", base=30) for n in sorted(names)]
        allareas.extend(ents)
        add_q(f"area.{f[:-5]}", f"Name an area of {isl}", ISLAND_TOPIC.get(isl, "Places"), "area", ents, dom="area",
              min_n=5)
    islands = [ent("island", n, fact=f"Island ({code})", base=60) for code, n in areas.items()
               if code not in ("dungeon",)]
    add_q("island.all", "Name a SkyBlock island", "Places", "island", islands, dom="island",
          note="(anywhere with its own server you can warp to)")
    byisl = collections.defaultdict(list)
    allnpc = []
    for npc, isls in npc_island.items():
        where = ", ".join(sorted(areas.get(i, title_id(i)) for i in isls))
        e = ent("npc", npc, fact=f"NPC · {where}", base=30)
        allnpc.append(e)
        for i in isls:
            byisl[i].append(e)
    for code, es in sorted(byisl.items()):
        isl = areas.get(code, title_id(code))
        add_q(f"npc.isl.{code}", f"Name an NPC {at_island(isl)}", ISLAND_TOPIC.get(isl, "NPCs"), "npcisland",
              es, dom="npc", min_n=5)
    add_q("npc.all", "Name a SkyBlock NPC", "NPCs", "npc", allnpc, dom="npc", note="(anyone you can talk to)")
    abi = S.nc("abiphone.json")
    add_q("npc.abiphone", "Name a contact you can add to your Abiphone", "NPCs", "npc",
          [ent("npc", n, fact="Abiphone contact · " + " ".join(clean(x) for x in (v.get("requirement") or [])).lstrip("- "), base=30)
           for n, v in abi.items()], dom="npc")
    return allareas, allnpc


THE_ISLANDS = {"Hub", "Rift", "Crimson Isle", "Dwarven Mines", "Crystal Hollows", "Deep Caverns", "Gold Mine",
               "Farming Islands", "Garden", "Dungeon Hub", "Glacite Mineshafts", "Glacite Tunnels", "Park",
               "Backwater Bayou", "Lotus Atoll", "Barn", "Mushroom Desert", "End", "Safari"}


def at_island(isl):
    """'in the Hub', 'on the Crimson Isle', 'in The End', 'on your Private Island'."""
    if isl == "Private Island":
        return "on your Private Island"
    base = isl[4:] if isl.lower().startswith("the ") else isl
    the = ("The " if base == "End" else "the ") if (isl.lower().startswith("the ") or base in THE_ISLANDS) else ""
    prep = "on" if re.search(r"(Isle|Islands?|Atoll)$", base) else "in"
    return f"{prep} {the}{base}"


def gen_garden(I):
    S = I.S
    vis = S.sc("Garden.json").get("visitors") or {}
    allv = []
    byr = collections.defaultdict(list)
    rb = {"uncommon": 45, "rare": 40, "legendary": 40, "mythic": 45, "special": 35}
    for nm, v in vis.items():
        r = (v.get("rarity") or "").upper()
        need = ", ".join(v.get("need_items") or [])
        e = ent("visitor", nm, fact=" · ".join(x for x in [f"{r} Garden visitor" if r else "Garden visitor",
                                                           f"wants {need}" if need else None] if x),
                base=rb.get(r.lower(), 35))
        allv.append(e)
        byr[r].append(e)
    add_q("garden.visitors", "Name a Garden visitor", "Garden", "garden", allv, dom="visitor")
    for r, es in sorted(byr.items()):
        if r:
            add_q(f"garden.vis.{r}", f"Name {a_an(r)} {r} Garden visitor", "Garden", "gardenvis", es, dom="visitor")
    crops = [ent("collection", I.name(c) or title_id(c), fact="Garden crop with milestones", base=60)
             for c in (S.nc("garden.json").get("crop_milestones") or {})]
    add_q("garden.crops", "Name a crop you can grow on the Garden", "Garden", "garden", crops, dom="collection",
          note="(the crops with Garden milestones)")


def ordered(ents, start=200, step=0.85, floor=25):
    """Give a list that's in the game's own order a gently falling familiarity."""
    out = []
    for i, e in enumerate(x for x in ents if x is not None):
        e.base = max(floor, start * step ** i)
        out.append(e)
    return out


def gen_misc(I):
    S = I.S
    # attribute shards (Hunting)
    shards = S.nc("attribute_shards.json").get("attributes") or []
    rb = {"COMMON": 40, "UNCOMMON": 35, "RARE": 30, "EPIC": 30, "LEGENDARY": 35}
    alls, byal, byfam, byrar, abil = [], collections.defaultdict(list), collections.defaultdict(list), collections.defaultdict(list), []
    for a in shards:
        nm = clean(a.get("displayName"))
        r = a.get("rarity", "")
        fam = ", ".join(a.get("family") or [])
        refs = I.ref.get(a.get("internalName", ""), 0)
        e = ent("shard", nm, fact=" · ".join(x for x in [f"{r} {a.get('alignment', '')} shard".replace("  ", " "),
                                                         f"ability: {a.get('abilityName')}" if a.get("abilityName") else None,
                                                         f"{fam} family" if fam else None] if x),
                base=rb.get(r, 30) + 8 * math.log2(1 + refs))
        alls.append(e)
        byal[a.get("alignment")].append(e)
        byrar[r].append(e)
        for f in a.get("family") or []:
            byfam[f].append(e)
        if a.get("abilityName"):
            abil.append(ent("misc", clean(a["abilityName"]), fact=f"Attribute from the {nm} shard", base=e.base))
    add_q("shard.all", "Name an attribute shard", "Hunting", "shard", alls, note="(the creature shards from Hunting)")
    add_q("shard.abilities", "Name an attribute from a Hunting shard", "Hunting", "shard", abil,
          note="(the attribute name, e.g. what a shard levels up)")
    for al, es in sorted(byal.items(), key=lambda x: str(x[0])):
        if al:
            add_q(f"shard.al.{al}", f"Name {a_an(al)} {al}-aligned attribute shard", "Hunting", "shardgrp", es)
    for r, es in sorted(byrar.items()):
        if r:
            add_q(f"shard.rar.{r}", f"Name {a_an(r)} {r} attribute shard", "Hunting", "shardgrp", es)
    # No "Name a shard from the X family" prompts: NEU lists no family for 91 of its 325 shards
    # (Titanoboa, Water Snake, Queen Snake...), so a family list would turn right answers away.
    nofam = sum(1 for a in shards if not a.get("family"))
    for f, es in sorted(byfam.items()):
        DROPPED.append((f"shard.fam.{key(f).replace(' ', '_')}", f"Name a shard from the {f} family",
                        f"family data incomplete ({nofam} of {len(shards)} shards have none listed)"))
    # Hoppity rabbits
    rab = S.nc("hoppity.json").get("hoppity", {}).get("rarities", {})
    rbase = {"common": 15, "uncommon": 15, "rare": 20, "epic": 25, "legendary": 40, "mythic": 60, "divine": 70}
    for r, d in rab.items():
        names = d.get("rabbits") or []
        if r in ("common", "uncommon", "rare") or not names:
            continue
        add_q(f"rabbit.{r}", f"Name {a_an(r.upper())} {r.upper()} rabbit from Hoppity's collection", "Events", "rabbit",
              [ent("rabbit", title_id(n), fact=f"{r.upper()} Hoppity rabbit", base=rbase.get(r, 20)) for n in names],
              min_n=5)
    # mayors and their perks
    mayors, perks = [], []
    cur = (S.election.get("mayor") or {}).get("name")
    for iid, j in S.neu.items():
        m = re.match(r"^(.*?) \((?:Disgraced Special |Retired |Special )?Mayor\)$", clean(j.get("displayname")))
        if not m:
            continue
        nm = m.group(1)
        plist = []
        lore = j.get("lore") or []
        for ix in range(1, len(lore) - 1):
            line = lore[ix]
            if (lore[ix - 1] == "" and line.startswith("§") and not line.startswith(("§7", "§8"))
                    and lore[ix + 1].startswith("§7")):
                p = clean(line)
                if 2 < len(p) < 40 and ":" not in p:
                    plist.append(p)
        fact = " · ".join(x for x in ["Current mayor in this data" if nm == cur else "Mayor",
                                       ("Perks: " + ", ".join(plist[:4])) if plist else None] if x)
        me = ent("mayor", nm, fact=fact, base=60)
        mayors.append(me)
        for p in plist:
            perks.append(ent("perk", p, fact=f"Mayor perk of {nm}", base=max(30, 0.4 * fame_of(me, "mayor"))))
    add_q("mayor.all", "Name a SkyBlock mayor", "Economy", "mayor", mayors, dom="mayor", min_n=5)
    add_q("mayor.perks", "Name a mayor perk", "Economy", "mayor", perks, dom="perk")
    # HOTM / HOTF perks
    for fname, root, prompt, topic, qid in [("hotmlayout.json", "hotm", "Name a Heart of the Mountain perk", "Mining", "hotm"),
                                            ("hotflayout.json", "hotf", "Name a Heart of the Forest perk", "Foraging", "hotf")]:
        perks2 = S.nc(fname).get(root, {}).get("perks", {})
        es = []
        for pid, p in perks2.items():
            pw = title_id(p.get("powder", "")) if p.get("powder") else None
            fact = " · ".join(x for x in [prompt.split("Name a ")[1].replace(" perk", ""),
                                           f"max level {p.get('maxLevel')}" if p.get("maxLevel") else None,
                                           f"costs {pw}" + ("" if pw and "Whisper" in pw else " Powder") if pw else None] if x)
            es.append(ent("perk", clean(p.get("name")) or title_id(pid), fact=fact, base=45))
        add_q(f"{qid}.perks", prompt, topic, qid, es, dom="perk")
    # potions
    pots = {}
    for iid, j in S.neu.items():
        if not iid.startswith("POTION_") or ";" not in iid:
            continue
        dn = clean(j.get("displayname"))
        m = re.match(r"^(.*?)\s+(?:[IVX]+)\s+(?:Splash )?Potion$", dn)
        base = m.group(1) if m else re.sub(r"\s+(Splash )?Potion$", "", dn)
        lvl = iid.split(";")[1] if ";" in iid else "1"
        cur_max = pots.get(base, 0)
        pots[base] = max(cur_max, int(lvl) if lvl.isdigit() else 1)
    add_q("potion.all", "Name a potion effect you can get from a SkyBlock potion", "Items", "potion",
          [ent("potion", b, fact=f"Potion · up to level {ROMAN[m] if m < len(ROMAN) else m}", base=50,
               aliases=[b + " potion"]) for b, m in pots.items()])
    # dyes
    dyes = S.nc("dyes.json")
    # the "animated" list also has Fairy armor, whose colours cycle: keep real dyes only
    dents = [I.ent(d) for grp in ("animated", "static") for d in (dyes.get(grp) or {})
             if d.startswith("DYE_") or d.endswith("_DYE")]
    add_q("dye.all", "Name a dye", "Items", "dye", dents, dom="item")
    # Maxwell accessory powers, fame ranks, belts, arrows, gemstones, essences, dojo, CI minibosses
    powers = [ent("power", p, fact="Accessory power from Maxwell", base=45) for p in S.sc("MaxwellPowers.json")["powers"]
              if p != "No Power"]
    add_q("maxwell.powers", "Name an Accessory Power you can pick at Maxwell", "Items", "maxwell", powers)
    fr = S.sc("FameRank.json")["fame_rank"]
    add_q("fame.ranks", "Name a Fame rank", "Economy", "smalllist",
          ordered([ent("misc", v["name"], fact=f"Needs {v.get('fame_required', 0):,} fame · {v.get('votes')} votes", base=40)
                   for v in fr.values()], start=160, step=0.86), min_n=5)
    belts = S.sc("Belts.json")["belts"]
    add_q("dojo.belts", "Name a Dojo belt colour", "Crimson Isle", "smalllist",
          ordered([ent("misc", re.sub(r" Belt$", "", clean(b)), fact=f"{clean(b)} · {p} Dojo points", base=50,
                       aliases=[clean(b)]) for b, p in belts.items()], start=220, step=0.8), min_n=5)
    rep = S.sc("CrimsonIsleReputation.json")
    add_q("dojo.tests", "Name a Dojo test on the Crimson Isle", "Crimson Isle", "smalllist",
          ordered([ent("misc", f"Test of {t}", fact="Crimson Isle Dojo challenge", base=50, aliases=[t])
                   for t in rep.get("DOJO", {})], start=150, step=0.85), min_n=5)
    add_q("ci.minibosses", "Name a Crimson Isle miniboss", "Crimson Isle", "smalllist",
          [ent("mob", m, fact="Crimson Isle miniboss (reputation quests)", base=60) for m in rep.get("MINIBOSS", {})],
          dom="mob", min_n=5)
    arrows = S.sc("ArrowTypes.json")["arrows"]
    add_q("arrow.types", "Name a type of arrow you can put in your Quiver", "Combat", "smalllist",
          [ent("item", v["arrow"], base=40) for k, v in arrows.items() if k != "NONE"], dom="item")
    gemtypes = S.nc("gemstones.json").get("gemstoneTypes") or {}
    add_q("gem.types", "Name a type of Gemstone", "Mining", "smalllist",
          ordered([ent("misc", title_id(g), fact=f"Gemstone · boosts {v.get('statName', '?')}", base=60)
                   for g, v in gemtypes.items()], start=260, step=0.86))
    ess = S.nc("essenceshops.json")
    add_q("ess.types", "Name a type of Essence", "Dungeons", "smalllist",
          ordered([ent("misc", title_id(k.replace("ESSENCE_", "")) + " Essence", fact="Essence type", base=60,
                       aliases=[title_id(k.replace("ESSENCE_", ""))]) for k in ess], start=300, step=0.82))
    # slayer minibosses and slayer drops
    sl = S.sc("Slayer.json")
    minis = []
    for boss, tiers in (sl.get("mini_bosses") or {}).items():
        for t, lst in tiers.items():
            for m in lst:
                minis.append(ent("mob", clean(m.get("name")), fact=f"{title_id(boss)} Slayer miniboss (tier {t}+)", base=45))
    add_q("slayer.minis", "Name a Slayer miniboss", "Slayer", "slayer", minis, dom="mob")
    # Slayer boss drops come from the bosses' own drop tables (gen_mobs). SkyHanni's profit
    # tracker list isn't used: it counts everything picked up during the quest, so it has the
    # Rotten Flesh and Bone of the mobs killed to spawn the boss. Those prompts go in Slayer.
    prof = S.sc("SlayerProfitTrackerItems.json").get("slayers") or {}
    for boss in prof:
        q = next((q for q in QUESTIONS if q["id"] == f"drop.{key(boss).replace(' ', '_')}"), None)
        if q is None:
            DROPPED.append((f"slayer.drops.{key(boss).replace(' ', '_')}", boss, "no drop table for this boss"))
        else:
            q["cat"] = "Slayer"
    diana = S.sc("DianaDrops.json").get("diana_drops") or []
    add_q("diana.drops", "Name a drop from Diana's Mythological Ritual", "Events", "diana",
          [I.ent(i) for i in diana if i != "SKYBLOCK_COIN"], dom="item")


# ------------------------------------------------------------- word games
WORD_SKIP = GENERIC | STOP | {"minion", "enchanted", "travel", "scroll", "portal", "fragment", "rune",
                              "skin", "dye", "book", "shard", "gem", "gemstone", "edition", "signature",
                              "upgrade", "level", "tier", "x", "s", "fine", "rough", "flawed", "flawless", "perfect",
                              "music", "disc", "stair", "organic", "carpet", "pane", "slab", "wool", "lamp",
                              "fence", "stained", "hardened", "terracotta"}


def gen_words(I, pools):
    """'Name an item with X in its name' plus cross-kind theme words."""
    # Every item counts, furniture (Dark Oak Chair) and mementos included. Not cosmetics, whose
    # API names run together ("DarkWolf"), nor the numbered Catacombs passes.
    items, vanilla, furniture = {}, {}, {}
    for iid, it in I.S.items.items():
        if it.get("category") in ("COSMETIC", "DUNGEON_PASS"):
            continue
        e = I.ent(iid)
        if e is not None:
            items[e.key] = e
            vanilla[e.key] = vanilla.get(e.key, True) and bool((I.S.neu.get(iid) or {}).get("vanilla"))
            furniture[e.key] = furniture.get(e.key, True) and bool(it.get("furniture"))
    byword = collections.defaultdict(dict)
    for k, e in items.items():
        for w in set(k.split()):
            if len(w) >= 3 and w.isalpha() and w not in WORD_SKIP:
                byword[w][k] = e
    for w, es in sorted(byword.items()):
        if 8 <= len(es) <= 150:
            disp = display_word(w, es.values())
            prompt = f"Name an item with “{disp}” in its name"
            # "Cyan", "Banner", "Glass": nearly all plain Minecraft blocks, no SkyBlock knowledge
            if sum(vanilla[k] for k in es) >= 0.8 * len(es):
                DROPPED.append((f"word.item.{w}", prompt, "mostly vanilla Minecraft items"))
                continue
            # furniture counts as an answer, but "Chair" or "Plushy" is no prompt of its own
            if len(es) - sum(furniture[k] for k in es) < 8:
                DROPPED.append((f"word.item.{w}", prompt, "mostly furniture"))
                continue
            # A short Minecraft name with the word is what anyone says first: Baked Potato for
            # "Baked". Not every variant: "Light Gray Hardened Clay" isn't the first "Clay".
            top = max(fame_of(e, "item") for e in es.values())
            add_q(f"word.item.{w}", prompt, "Wordplay", "worditem", list(es.values()), dom="item",
                  fame_fn=lambda e, top=top: top + 0.01 * fame_of(e, "item")
                  if (vanilla.get(e.key) or e.key in VANILLA_K) and len(e.key.split()) <= 2 else fame_of(e, "item"))
    enchanted = [e for k, e in items.items() if k.startswith("enchanted ")]
    add_q("word.item.enchanted", "Name an Enchanted material (“Enchanted ___”)", "Items", "worditem", enchanted,
          dom="item", max_n=600)
    everything = {}
    for kind, es in pools.items():
        for e in es:
            if e is not None:
                everything.setdefault(e.key, e)
    for e in items.values():
        everything.setdefault(e.key, e)
    byw = collections.defaultdict(dict)
    for k, e in everything.items():
        for w in set(k.split()):
            if len(w) >= 3 and w.isalpha() and w not in WORD_SKIP:
                byw[w][k] = e
    for w, es in sorted(byw.items()):
        kinds = {e.kind for e in es.values()}
        if len(kinds) >= 3 and 10 <= len(es) <= 250 and len([e for e in es.values() if e.kind != "item"]) >= 4:
            disp = display_word(w, es.values())
            add_q(f"word.any.{w}", f"Name anything in SkyBlock with “{disp}” in its name", "Wordplay", "wordany",
                  list(es.values()), note="(items, mobs, NPCs, pets, places…)")


def display_word(w, ents):
    for e in ents:
        for tok in re.findall(r"[A-Za-z]+", e.name):
            if sing(tok.lower()) == w:
                return tok.capitalize() if tok.islower() else tok
    return w.capitalize()


def gen_letters(pools):
    spec = [("pet", "a pet", "Pets"), ("mob", "a mob", "Combat"), ("npc", "an NPC", "NPCs"),
            ("enchant", "an enchantment", "Enchanting"), ("armorset", "an armor set", "Items"),
            ("sea", "a sea creature", "Fishing"), ("accessory", "an accessory", "Items"),
            ("sword", "a sword", "Combat"), ("visitor", "a Garden visitor", "Garden"),
            ("reforge", "a reforge", "Items"), ("shard", "an attribute shard", "Hunting")]
    for pool, what, topic in spec:
        byl = collections.defaultdict(dict)
        for e in pools.get(pool, []):
            if e is not None and e.key[:1].isalpha():
                byl[e.key[0]][e.key] = e
        for letter, es in sorted(byl.items()):
            if len(es) >= 6:
                L = letter.upper()
                add_q(f"letter.{pool}.{L}", f"Name {what} that starts with “{L}”", topic, f"letter.{pool}",
                      list(es.values()), dom=None if pool in ("accessory", "sword") else pool)


def gen_curated():
    for c in CURATED:
        ents = []
        for name, f, fact in c["answers"]:
            e = ent("cur:" + c["id"], name, fact=fact or "", base=f, dom="cur")
            if e is not None and not e.fact:
                for (kind, k), other in ENTS.items():
                    if k == e.key and other.fact and not kind.startswith("cur:"):
                        e.fact = other.fact
                        break
            ents.append(e)
        add_q(c["id"], c["prompt"], c["cat"], "curated." + c["id"], ents, note=c.get("note"), min_n=5,
              fame_fn=lambda e: e.base)


# ================================================================== scoring
TIERS = ["COMMON", "LOWBALLED", "RARE", "VERY", "CRAZY", "RNGESUS"]
GAMMA = 1.6


def tierize(q):
    ans = q["answers"]
    n = len(ans)
    w = [max(f, 1.0) ** GAMMA for _, f, _ in ans]
    tot = sum(w)
    share = [x / tot for x in w]
    top5 = sum(sorted((f for _, f, _ in ans), reverse=True)[:5])
    pmiss = min(.75, max(.05, .05 + .6 * math.exp(-top5 / 300)))
    if q.get("subj") is not None:
        # "Name an item sold by <someone nobody remembers>" is harder than its answers suggest
        pmiss = min(.75, pmiss + .2 * max(0.0, 1 - q["subj"] / 200))
    order = sorted(range(n), key=lambda i: (-share[i], len(ans[i][0].name), ans[i][0].name))
    cap_c = max(1, min(8, round(.22 * n)))
    cap_r = max(1, round(.30 * n))
    cap_v = max(1, round(.35 * n))
    # answers with exactly the same share move together as one group
    groups = []
    for i in order:
        if groups and math.isclose(share[groups[-1][0]], share[i], rel_tol=1e-9):
            groups[-1].append(i)
        else:
            groups.append([i])
    tiers = [4] * n
    cum, c_c, c_r, c_v = 0.0, 0, 0, 0
    for gi, g in enumerate(groups):
        gs = share[g[0]] * len(g)
        at = cum if len(g) == 1 else cum + gs / 2   # a tied group is placed by its middle
        if gi == 0 or (at < .45 and c_c < cap_c):
            t, c_c = 0, c_c + len(g)
        elif at < .75 and c_r < cap_r:
            t, c_r = 2, c_r + len(g)
        elif at < .92 and c_v < cap_v:
            t, c_v = 3, c_v + len(g)
        else:
            t = 4
        for i in g:
            tiers[i] = t
        cum += gs
    if n >= 6 and 4 not in tiers and len(groups) > 1:
        last = groups[-1]
        if len(last) <= n // 2 or share[last[0]] <= 0.5 * share[order[0]]:
            for i in last:
                tiers[i] = 4
    for i, (_, _, trap) in enumerate(ans):
        if trap and tiers[i] >= 2:
            tiers[i] = 1
    if n >= 8:
        # The RNGesus drop is the rarest answer on the table. If several share the lowest
        # estimate, take the one with the most to say (it gets the loot table's RNGesus card)
        # and nudge it below the others so it is still strictly the rarest.
        crazy = [i for i in order if tiers[i] == 4]
        if crazy:
            low = share[crazy[-1]]
            tied = [i for i in crazy if math.isclose(share[i], low, rel_tol=1e-9)]
            fact = lambda i: ans[i][0].fact
            pick = min(tied, key=lambda i: (not fact(i) or fact(i).startswith("Sells to"), -len(fact(i)), ans[i][0].name))
            tiers[pick] = 5
            if len(tied) > 1:
                share[pick] *= 0.8
    q["pmiss"] = pmiss
    q["diff"] = 0 if pmiss < .10 else 1 if pmiss < .22 else 2 if pmiss < .42 else 3
    q["rows"] = sorted(((ans[i][0], tiers[i], max(1, round(share[i] * (1 - pmiss) * 1e6))) for i in range(n)),
                       key=lambda r: (-r[2], r[0].name))


FAMILY_RANK = {"curated": 0, "itemcat": 1, "armor": 1, "pet": 1, "pettype": 1, "sea": 1, "enchant": 1,
               "enchtype": 1, "reforge": 1, "reftype": 1, "collection": 1, "minion": 1, "skill": 1, "island": 1,
               "mayor": 1, "hotm": 1, "hotf": 1, "potion": 1, "garden": 1, "trophy": 1, "mobisland": 1, "mobs": 1,
               "npc": 1, "smalllist": 1, "shard": 1, "slayer": 1, "diana": 1, "dungeon": 2, "rift": 2,
               "worditem": 5, "wordany": 5, "letter": 6, "craft": 4, "drops": 3, "shop": 4, "statcat": 3,
               "rarity": 3}


def dedupe_questions():
    keep = []
    sets = []
    QUESTIONS.sort(key=lambda q: FAMILY_RANK.get(q["fam"].split(".")[0], 2))
    for q in QUESTIONS:
        ks = frozenset(e.key for e, _, _ in q["answers"])
        dup = None
        for other, oks in sets:
            if abs(len(oks) - len(ks)) <= 0.15 * max(len(ks), len(oks)):
                inter = len(ks & oks)
                if inter / len(ks | oks) >= 0.85:
                    dup = other
                    break
        if dup:
            DROPPED.append((q["id"], q["prompt"], f"near-duplicate of {dup['id']}"))
            continue
        keep.append(q)
        sets.append((q, ks))
    QUESTIONS[:] = keep


# =================================================================== output
def write_bank(path, sources):
    ents, kinds = [], []
    kind_ix = {}
    for q in QUESTIONS:
        for e, _, _ in q["rows"]:
            if e.idx is None:
                e.idx = len(ents)
                ents.append(e)
    for e in ents:
        lab = KIND_LABEL.get(e.kind, "")
        if lab not in kind_ix:
            kind_ix[lab] = len(kinds)
            kinds.append(lab)
    out = {
        "v": 1,
        "built": datetime.date.today().isoformat(),
        "sources": sources,
        "generic": sorted(GENERIC),
        "kinds": kinds,
        "e": [[e.name, e.fact, kind_ix[KIND_LABEL.get(e.kind, "")]] + ([e.aliases] if e.aliases else []) for e in ents],
        "q": [{"id": q["id"], "p": q["prompt"], "n": q["note"], "c": q["cat"], "f": q["fam"], "d": q["diff"],
               "m": round(q["pmiss"], 3), "a": [[e.idx, t, s] for e, t, s in q["rows"]]} for q in QUESTIONS],
    }
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write("/* Generated by tools/build_bank.py from public SkyBlock data. Do not edit by hand. */\n")
        f.write("window.RARE_DROP_BANK = ")
        json.dump(out, f, ensure_ascii=False, separators=(",", ":"))
        f.write(";\n")
    return len(ents)


def write_report(path, n_ents, areas):
    L = []
    by_fam = collections.Counter(q["fam"].split(".")[0] for q in QUESTIONS)
    by_cat = collections.Counter(q["cat"] for q in QUESTIONS)
    by_d = collections.Counter(q["diff"] for q in QUESTIONS)
    L.append(f"Questions: {len(QUESTIONS)}   answer entities: {n_ents}   dropped: {len(DROPPED)}")
    L.append("Difficulty: " + ", ".join(f"{['easy', 'medium', 'hard', 'brutal'][d]} {c}" for d, c in sorted(by_d.items())))
    L.append("Families: " + ", ".join(f"{k} {v}" for k, v in by_fam.most_common()))
    L.append("Topics: " + ", ".join(f"{k} {v}" for k, v in by_cat.most_common()))
    L.append("Island codes: " + ", ".join(f"{k}={v}" for k, v in areas.items()))
    L.append("")
    L.append("== Curated fame names that matched nothing (check spelling) ==")
    for dom, table in FAME_K.items():
        miss = sorted(k for k in table if k not in FAME_HIT[dom] and k not in FAME_HIT["(cross)"])
        if miss:
            L.append(f"  {dom}: " + "; ".join(miss))
    L.append("")
    L.append("== Dropped questions ==")
    for qid, p, why in DROPPED:
        L.append(f"  {qid}: {p} -- {why}")
    L.append("")
    L.append("== All questions (tier letters: C=common L=lowballed R=rare V=very rare Z=crazy *=RNGesus) ==")
    for q in QUESTIONS:
        rows = q["rows"]
        head = "; ".join(f"{e.name} {'CLRVZ*'[t]}{s / 1e4:.1f}%" for e, t, s in rows[:6])
        rng = next((e.name for e, t, _ in rows if t == 5), "-")
        L.append(f"[{q['id']}] {q['prompt']} {q['note'] or ''} | n={len(rows)} d={q['diff']} miss={q['pmiss']:.2f}"
                 f" | {head} | RNGesus: {rng}")
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(L) + "\n")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--hypixel", required=True)
    ap.add_argument("--neu", required=True)
    ap.add_argument("--skyhanni", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--report", required=True)
    ap.add_argument("--market", help="auction house and bazaar summary from tools/market.py (optional)")
    a = ap.parse_args()
    S = Src(a.hypixel, a.neu, a.skyhanni, a.market)
    I = ItemIndex(S)
    areas = dict(S.nc("islands.json").get("area_names", {}))
    npc_shop, npc_island, mobs = gen_shops_drops_craft(I)
    sets = armor_sets(I)

    gen_item_categories(I)
    gen_rarity_category(I)
    gen_stats(I)
    gen_requirements(I)
    gen_essence_gems(I)
    gen_armor(I, sets)
    gen_abilities(I)
    gen_shop_questions(I, npc_shop, npc_island, areas)
    gen_craft(I)
    mobents = gen_mobs(I, mobs, areas)
    seaents = gen_sea(I)
    petents = gen_pets(I)
    enchents = gen_enchants(I)
    gen_reforges(I)
    gen_collections_minions_skills(I)
    areaents, npcents = gen_places(I, npc_island, areas)
    gen_garden(I)
    gen_misc(I)
    gen_curated()

    def items_in(cat):
        return [I.ent(i) for i, it in S.items.items() if it.get("category") == cat]

    pools = {
        "pet": petents, "mob": mobents, "npc": npcents, "enchant": enchents, "sea": seaents, "area": areaents,
        "armorset": [e for (k, _), e in ENTS.items() if k == "armorset"],
        "accessory": items_in("ACCESSORY"), "sword": items_in("SWORD"),
        "visitor": [e for (k, _), e in ENTS.items() if k == "visitor"],
        "reforge": [e for (k, _), e in ENTS.items() if k == "reforge"],
        "shard": [e for (k, _), e in ENTS.items() if k == "shard"],
        "mayor": [e for (k, _), e in ENTS.items() if k == "mayor"],
        "collection": [e for (k, _), e in ENTS.items() if k == "collection"],
        "island": [e for (k, _), e in ENTS.items() if k == "island"],
    }
    gen_words(I, {k: v for k, v in pools.items() if k not in ("accessory", "sword")})
    gen_letters(pools)

    dedupe_questions()
    for q in QUESTIONS:
        tierize(q)
    sources = [
        "Hypixel SkyBlock public API resources (items, collections, skills, election)",
        "NotEnoughUpdates-REPO (items, NPCs, mobs, pets, recipes, constants)",
        "SkyHanni-REPO (enchantments, sea creatures, Garden visitors, trophy fish, slayers, island areas)",
    ]
    if a.market:
        sources.append("Hypixel SkyBlock auction house and bazaar snapshot (sellers per item, prices)")
    n = write_bank(a.out, sources)
    write_report(a.report, n, areas)
    print(f"{len(QUESTIONS)} questions, {n} answer entities, {len(DROPPED)} dropped -> {a.out}")


if __name__ == "__main__":
    main()
