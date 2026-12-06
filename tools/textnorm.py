"""Answer normalisation shared by the build script.

js/match.js mirrors these functions exactly: keep the two in step.
"""
import re
import unicodedata

CODE_RE = re.compile(r"§.|%%[a-z_]+%%")
ACRONYM_RE = re.compile(r"\b(?:[a-z0-9]\.){2,}[a-z0-9]?")
# Little words a name can do without, and the ways they get mistyped ("aspect of teh dragons").
STOP = {"the", "of", "a", "an", "and",
        "teh", "hte", "th", "thw", "tge", "rhe", "yhe", "tje", "thhe", "tthe",
        "fo", "pf", "ofthe", "ofteh", "adn", "nad", "amd", "abd"}
IRREG = {
    "wolves": "wolf", "leaves": "leaf", "knives": "knife", "elves": "elf",
    "hooves": "hoof", "halves": "half", "thieves": "thief", "shelves": "shelf",
    "lives": "life", "calves": "calf", "loaves": "loaf", "scarves": "scarf",
    "teeth": "tooth", "feet": "foot", "geese": "goose", "mice": "mouse",
    "fungi": "fungus", "cacti": "cactus", "shoes": "shoe",
}


def clean(s):
    """Strip Minecraft colour codes and squeeze whitespace."""
    return " ".join(CODE_RE.sub("", str(s or "")).split())


def norm(s):
    s = unicodedata.normalize("NFKD", clean(s))
    s = "".join(c for c in s if not unicodedata.combining(c)).lower()
    s = s.replace("&", " and ")
    # "L.A.S.R." -> "lasr", so the dotted letters don't fall apart into stop words
    s = ACRONYM_RE.sub(lambda m: m.group(0).replace(".", ""), s)
    s = re.sub(r"['’`]", "", s)
    s = re.sub(r"[^a-z0-9]+", " ", s)
    return " ".join(s.split())


def sing(w):
    if w in IRREG:
        return IRREG[w]
    if len(w) <= 3:
        return w
    if w.endswith("ies") and len(w) > 4:
        return w[:-3] + "y"
    if w.endswith(("ches", "shes", "sses")) or (w.endswith("oes") and len(w) > 4):
        return w[:-2]
    if w.endswith("ie"):
        return w[:-2] + "y"
    if w.endswith("s") and not w.endswith(("ss", "us", "is")):
        return w[:-1]
    return w


def key(s):
    n = norm(s)
    ws = [sing(w) for w in n.split() if w not in STOP]
    return " ".join(ws) if ws else n


def compact(s):
    return key(s).replace(" ", "")
