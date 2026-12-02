"""Stage 1, step 1: download the Pokémon card catalog from tcgcsv.com.

Saves raw JSON to data/raw/catalog/:
  groups.json              -> every Pokémon set ("group" in TCGplayer terms)
  products_{groupId}.json  -> every product in that set (cards and sealed)

Files that already exist are skipped, so running this again never
re-downloads anything. Delete a file to force a fresh copy.

Run from the project folder:  .venv/Scripts/python -m src.download_catalog
"""
import json
import time
from pathlib import Path

import requests

BASE_URL = "https://tcgcsv.com/tcgplayer/3"  # category 3 = Pokémon
HEADERS = {"User-Agent": "pokemon-tcg-prices/0.1"}  # tells tcgcsv who is asking
PAUSE_SECONDS = 0.25  # wait between requests so we don't hammer the site

PROJECT_DIR = Path(__file__).resolve().parents[1]
CATALOG_DIR = PROJECT_DIR / "data" / "raw" / "catalog"


def fetch_json(url: str, save_to: Path) -> dict:
    """Return the JSON at `url`, using the saved copy if we already have one."""
    if save_to.exists():
        return json.loads(save_to.read_text(encoding="utf-8"))

    response = requests.get(url, headers=HEADERS, timeout=60)
    response.raise_for_status()  # crash loudly on 404 / 500 instead of saving junk
    data = response.json()
    if not data.get("success"):
        raise RuntimeError(f"tcgcsv reported an error for {url}: {data.get('errors')}")

    save_to.write_text(response.text, encoding="utf-8")
    time.sleep(PAUSE_SECONDS)  # only pause after a real download, not a cache hit
    return data


def main() -> None:
    CATALOG_DIR.mkdir(parents=True, exist_ok=True)

    groups = fetch_json(f"{BASE_URL}/groups", CATALOG_DIR / "groups.json")["results"]
    print(f"{len(groups)} sets found")

    total_products = 0
    for i, group in enumerate(groups, start=1):
        group_id = group["groupId"]
        products = fetch_json(
            f"{BASE_URL}/{group_id}/products",
            CATALOG_DIR / f"products_{group_id}.json",
        )["results"]
        total_products += len(products)
        if i % 25 == 0 or i == len(groups):
            print(f"  {i}/{len(groups)} sets done, {total_products} products so far")

    print(f"Done: {total_products} products across {len(groups)} sets")


if __name__ == "__main__":
    main()
