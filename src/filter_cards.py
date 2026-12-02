"""Step 1b: keep only the cards this project studies.

Keeps Illustration Rare / Special Illustration Rare Pokémon cards
from Scarlet & Violet (SV) and Mega Evolution (ME) sets that are already released.

Reads  data/processed/products.parquet, data/raw/catalog/groups.json
Writes data/processed/cards.parquet

Run from the project folder:  .venv/Scripts/python -m src.filter_cards
"""
import json
from pathlib import Path

import pandas as pd

PROJECT_DIR = Path(__file__).resolve().parents[1]
PRODUCTS_PATH = PROJECT_DIR / "data" / "processed" / "products.parquet"
GROUPS_PATH = PROJECT_DIR / "data" / "raw" / "catalog" / "groups.json"
OUT_PATH = PROJECT_DIR / "data" / "processed" / "cards.parquet"

RARITIES = ["Illustration Rare", "Special Illustration Rare"]
RELEASED_BEFORE = "2026-12-01"  # drops presale sets like ME07


def main() -> None:
    products = pd.read_parquet(PRODUCTS_PATH)

    # Set info (name, release date), renamed so it doesn't clash with the card's "name"
    with open(GROUPS_PATH, "r", encoding="utf-8") as f:
        groups_json = json.load(f)
    groups = pd.DataFrame(groups_json.get("results", []))
    groups = groups[["groupId", "name", "publishedOn"]].rename(columns={"name": "set_name"})

    df = products.merge(groups, on="groupId", how="left")

    # Only Pokémon have HP, which is cleaner than the messy "Card Type" labels
    cards = df[
        (df["set_name"].str.startswith(("SV", "ME")))
        & (df["Rarity"].isin(RARITIES))
        & (df["publishedOn"] < RELEASED_BEFORE)
        & (df["HP"].notna())
    ]

    print(f"{len(cards)} cards kept from {cards['set_name'].nunique()} sets")
    print(cards["Rarity"].value_counts().to_string())

    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    cards.to_parquet(OUT_PATH, index=False)


if __name__ == "__main__":
    main()
