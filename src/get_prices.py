"""Step 2: one day's TCGplayer prices for our cards.

Downloads one daily archive from tcgcsv (cached), extracts the price files
for the sets our cards come from, and joins prices onto the cards.

Reads  data/processed/cards.parquet
Writes data/processed/prices_latest.parquet

Run from the project folder:  .venv/Scripts/python -m src.get_prices
"""
import json
from pathlib import Path

import pandas as pd
import py7zr
import requests

PRICE_DATE = "2026-12-01"
ARCHIVE_URL = f"https://tcgcsv.com/archive/tcgplayer/prices-{PRICE_DATE}.ppmd.7z"
HEADERS = {"User-Agent": "pokemon-tcg-prices/0.1"}

PROJECT_DIR = Path(__file__).resolve().parents[1]
CARDS_PATH = PROJECT_DIR / "data" / "processed" / "cards.parquet"
ARCHIVE_PATH = PROJECT_DIR / "data" / "raw" / "archives" / f"prices-{PRICE_DATE}.ppmd.7z"
EXTRACT_DIR = PROJECT_DIR / "data" / "interim" / "prices"
OUT_PATH = PROJECT_DIR / "data" / "processed" / "prices_latest.parquet"


def download_archive() -> None:
    """Download the day's archive once; skip if we already have it."""
    if ARCHIVE_PATH.exists():
        return
    response = requests.get(ARCHIVE_URL, headers=HEADERS, timeout=120)
    response.raise_for_status()
    ARCHIVE_PATH.parent.mkdir(parents=True, exist_ok=True)
    ARCHIVE_PATH.write_bytes(response.content)  # .7z is binary, so bytes not text


def extract_prices(group_ids: list[int]) -> pd.DataFrame:
    """Pull only our sets' price files out of the archive into one table."""
    # Inside the archive, Pokémon (category 3) prices live at DATE/3/groupId/prices
    targets = [f"{PRICE_DATE}/3/{gid}/prices" for gid in group_ids]
    with py7zr.SevenZipFile(ARCHIVE_PATH) as archive:
        archive.extract(path=EXTRACT_DIR, targets=targets)

    rows = []
    for target in targets:
        path = EXTRACT_DIR / target
        if not path.exists():  # a set with no prices that day
            print(f"  no price file for {target}")
            continue
        data = json.loads(path.read_text(encoding="utf-8"))
        rows.extend(data["results"])
    return pd.DataFrame(rows)


def main() -> None:
    cards = pd.read_parquet(CARDS_PATH)
    download_archive()

    group_ids = sorted(cards["groupId"].unique().tolist())
    prices = extract_prices(group_ids)

    # Keep only the price columns we trust (highPrice is unreliable)
    prices = prices[["productId", "subTypeName", "marketPrice", "lowPrice", "midPrice"]]

    # Left join: every card stays, even if it has no price row
    df = cards[["productId", "name", "set_name", "Rarity"]].merge(prices, on="productId", how="left")
    df["price_date"] = PRICE_DATE

    print(f"{len(cards)} cards -> {len(df)} rows after joining prices")
    print("Printings per card:", df["subTypeName"].value_counts(dropna=False).to_dict())
    print(f"Missing marketPrice: {df['marketPrice'].isna().sum()}")
    print(df["marketPrice"].describe().round(2).to_string())

    df.to_parquet(OUT_PATH, index=False)


if __name__ == "__main__":
    main()
