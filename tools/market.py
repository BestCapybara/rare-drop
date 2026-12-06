"""Summarise a snapshot of the SkyBlock auction house and bazaar for build_bank.py.

    python3 tools/market.py <folder with auctions_*.json and bazaar.json> <out.json>

How many different players are selling an item says how widely it's owned, and its price
says whether it's a chase drop. Both come from Hypixel's public (keyless) endpoints:
/v2/skyblock/auctions (every page) and /v2/skyblock/bazaar.

Each auction carries its item as gzipped NBT; only the SkyBlock id is read from it.
Pets are counted per pet type, as "<TYPE>;PET".
"""
import base64
import gzip
import io
import json
import os
import statistics
import struct
import sys


def read_nbt(buf):
    f = io.BytesIO(buf)

    def num(fmt, n):
        return struct.unpack(fmt, f.read(n))[0]

    def payload(t):
        if t == 1:
            return num(">b", 1)
        if t == 2:
            return num(">h", 2)
        if t == 3:
            return num(">i", 4)
        if t == 4:
            return num(">q", 8)
        if t == 5:
            return num(">f", 4)
        if t == 6:
            return num(">d", 8)
        if t == 7:
            return f.read(num(">i", 4))
        if t == 8:
            return f.read(num(">H", 2)).decode("utf-8", "replace")
        if t == 9:
            et, n = f.read(1)[0], num(">i", 4)
            return [payload(et) for _ in range(n)]
        if t == 10:
            out = {}
            while True:
                tt = f.read(1)[0]
                if tt == 0:
                    return out
                name = f.read(num(">H", 2)).decode("utf-8", "replace")
                out[name] = payload(tt)
        if t == 11:
            return [num(">i", 4) for _ in range(num(">i", 4))]
        if t == 12:
            return [num(">q", 8) for _ in range(num(">i", 4))]
        raise ValueError(f"unknown NBT tag {t}")

    t = f.read(1)[0]
    f.read(num(">H", 2))
    return payload(t)


def auction_id(a):
    try:
        ea = read_nbt(gzip.decompress(base64.b64decode(a["item_bytes"])))["i"][0]["tag"]["ExtraAttributes"]
    except (KeyError, IndexError, TypeError, ValueError, OSError, EOFError, struct.error):
        return None
    iid = ea.get("id")
    if iid == "PET":
        try:
            ptype = json.loads(ea.get("petInfo") or "{}").get("type")
        except ValueError:
            return None
        return f"{ptype};PET" if ptype else None
    return iid if isinstance(iid, str) and iid else None


def main(src, out):
    sellers, listings, bins = {}, {}, {}
    pages = sorted((p for p in os.listdir(src) if p.startswith("auctions_") and p.endswith(".json")),
                   key=lambda p: int(p[9:-5]) if p[9:-5].isdigit() else 0)
    for p in pages:
        with open(os.path.join(src, p), encoding="utf-8") as f:
            data = json.load(f)
        for a in data.get("auctions") or []:
            iid = auction_id(a)
            if not iid:
                continue
            sellers.setdefault(iid, set()).add(a.get("auctioneer"))
            listings[iid] = listings.get(iid, 0) + 1
            if a.get("bin") and a.get("starting_bid"):
                bins.setdefault(iid, []).append(a["starting_bid"])
    with open(os.path.join(src, "bazaar.json"), encoding="utf-8") as f:
        products = json.load(f).get("products") or {}
    res = {
        "ah": {i: [len(sellers[i]), listings[i], round(statistics.median(bins[i])) if bins.get(i) else 0]
               for i in sorted(sellers)},
        "bz": {i: [round(q.get("sellPrice") or 0, 1), int((q.get("sellMovingWeek") or 0) + (q.get("buyMovingWeek") or 0))]
               for i, q in sorted((i, p.get("quick_status") or {}) for i, p in products.items())},
    }
    with open(out, "w", encoding="utf-8") as f:
        json.dump(res, f, sort_keys=True, separators=(",", ":"))
    print(f"{len(pages)} auction pages, {sum(listings.values())} listings of {len(sellers)} items; "
          f"{len(res['bz'])} bazaar products -> {out}")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    main(sys.argv[1], sys.argv[2])
