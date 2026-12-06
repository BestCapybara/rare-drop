#!/usr/bin/env bash
# Download fresh public SkyBlock data and rebuild data/bank.js.
#
#   tools/fetch_data.sh              # downloads into .data-cache/<timestamp>/
#   tools/fetch_data.sh ~/sb-data    # or into a folder you choose
#
# Needs curl, unzip and python3. Every run downloads into a new, empty folder,
# and the build reads those files as data only.
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
CACHE="${1:-$ROOT/.data-cache}"
RUN="$CACHE/$(date +%Y%m%d-%H%M%S)"
mkdir -p "$RUN/hypixel" "$RUN/neu" "$RUN/skyhanni" "$RUN/market"

echo "Downloading into $RUN"
for res in items collections skills election; do
  echo "  Hypixel API: $res"
  curl -fsSL "https://api.hypixel.net/v2/resources/skyblock/$res" -o "$RUN/hypixel/$res.json"
done

# Who sells what on the auction house, and bazaar prices: how widely an item is owned.
echo "  Hypixel API: bazaar"
curl -fsSL "https://api.hypixel.net/v2/skyblock/bazaar" -o "$RUN/market/bazaar.json"
echo "  Hypixel API: auction house"
curl -fsSL "https://api.hypixel.net/v2/skyblock/auctions?page=0" -o "$RUN/market/auctions_0.json"
PAGES="$(python3 -I -c 'import json, sys; print(int(json.load(open(sys.argv[1])).get("totalPages") or 1))' "$RUN/market/auctions_0.json")"
for ((p = 1; p < PAGES; p++)); do
  # auctions end while this runs, so the last page can vanish: stop there
  curl -fsSL "https://api.hypixel.net/v2/skyblock/auctions?page=$p" -o "$RUN/market/auctions_$p.json" \
    || { rm -f "$RUN/market/auctions_$p.json"; break; }
done
python3 -I -B "$ROOT/tools/market.py" "$RUN/market" "$RUN/market/market.json"

echo "  NotEnoughUpdates-REPO"
curl -fsSL "https://github.com/NotEnoughUpdates/NotEnoughUpdates-REPO/archive/refs/heads/master.zip" -o "$RUN/neu.zip"
unzip -q "$RUN/neu.zip" -d "$RUN/neu"

echo "  SkyHanni-REPO"
curl -fsSL "https://github.com/SkyHanniStudios/SkyHanni-REPO/archive/refs/heads/main.zip" -o "$RUN/skyhanni.zip"
unzip -q "$RUN/skyhanni.zip" -d "$RUN/skyhanni"

echo "Building the question bank"
python3 -I -B "$ROOT/tools/build_bank.py" \
  --hypixel "$RUN/hypixel" \
  --neu "$RUN/neu/NotEnoughUpdates-REPO-master" \
  --skyhanni "$RUN/skyhanni/SkyHanni-REPO-main" \
  --market "$RUN/market/market.json" \
  --out "$ROOT/data/bank.js" \
  --report "$ROOT/data/build-report.txt"

echo "Done. Reload the game to play with the new data."
