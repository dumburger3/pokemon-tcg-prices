# Pokémon TCG Prices Project: Plan

**Title:** What makes a Pokémon card expensive: popularity, nostalgia, or the art?

Agreed 2026-11-30. Older plans are in `archive/PLAN_old.md` (history only).

## Why this project exists

- **Resume gap:** Danny's projects have no LLM work. This adds a vision-LLM step whose quality is **measured**, plus a shipped app.
- **Fast to finish:** one day of prices plus the catalog, with no long data collection.
- **Unique topic:** pricing / market analytics, not another sports or bike-share project.
- **Personal:** Pokémon since childhood (Diamond & Pearl was his main game), and he follows the TCG world. A natural interview opener.

## The question

Take two cards of the same rarity from the same set. Why does one cost $3 and the other $80? Three hypotheses:

1. **Popularity:** fan-favourite Pokémon cost more (H0: fan votes have no relationship with price once set and rarity are controlled for).
2. **Nostalgia:** older generations (Gen 1, Gen 4) carry a premium beyond popularity.
3. **Art:** certain kinds of artwork sell for more (Pokémon size in the frame, other Pokémon in the art, trainer in the art…).

## Version 1 (goes on the resume)

| # | Step | Output | Who |
|---|---|---|---|
| 1 | **Card catalog:** flatten products; keep Illustration Rare (IR) and Special Illustration Rare (SIR) **Pokémon** cards from SV/ME sets; drop presale/unreleased sets and Trainer cards; write the exact filter down | `products.parquet`, `cards.parquet` | Danny writes `build_catalog.py` (TODOs), then we add the filter together |
| 2 | **Prices:** one recent day's archive; `marketPrice` (IR/SIR have one printing, so one price per card) | `prices_latest.parquet` | Claude, explained |
| 3 | **Pokémon name + popularity:** regex rules strip "ex", "Team Rocket's", "Iono's", regional forms and the card number, plus a small manual-fix table; join 2019 survey votes and generation | `card_pokemon.parquet`, unmatched list | Together |
| 4 | **Art tagger (vision LLM, the LLM showcase):** first check which tags vary on ~20 cards, then keep 3–4 objective tags (candidates: `pokemon_size`, `other_pokemon_in_art`, `trainer_in_art`, `background`). Danny hand-labels ~150 cards **before** seeing LLM output. Test 20 images and note the cost, then run on all; cache every response | `card_art_tags.parquet`, agreement table | Together; Danny labels |
| 5 | **Analysis:** regression of log(price) on popularity + generation + art tags, with set and rarity controls; standard errors clustered by Pokémon; 3–4 charts; Delta Reign check (fit with and without it) | Tables and charts | Together |
| 6 | **Streamlit app:** (a) analysis charts page; (b) predictor: upload a card photo → the vision LLM tags the art and names the Pokémon → popularity lookup → the regression gives an estimated price. Daily usage cap on the API key | Live app link | Together |
| 7 | **README** | Finished project | Together |

### Data

| Source | Notes |
|---|---|
| tcgcsv catalog (`data/raw/catalog/`, snapshot 2026-11-26) | Gives the **card name, not the Pokémon** (e.g. `Team Rocket's Dugtrio - 239/217`), so step 3 is needed. Has rarity, number, card type, `imageUrl`, `presaleInfo.isPresale`. A rough count found 765 IR/SIR cards in SV/ME sets, Trainers included. |
| tcgcsv prices | One day's archive, `https://tcgcsv.com/archive/tcgplayer/prices-YYYY-MM-DD.ppmd.7z`, read with `py7zr`. Key = productId + subTypeName. |
| Card images | TCGplayer CDN; replace `_200w.jpg` with `_in_1000x1000.jpg` for a large version. LLM tagging only; **never commit images**. |
| 2019 r/pokemon favourite-Pokémon survey (~52,800 responses, Gen 1–7) | Ranked CSV: `github.com/arturomoncadatorres/favorite-pokemon`, `data/df_ranked.csv`. Use log(votes + 1). It predates the 2020–21 card boom, so popularity can't be driven by card prices. Gen 8–9 cards fall outside it (state that). Reddit skews toward adult fans, who are the buyers. Credit it in the README. |

### Rules decided

- **Sets:** drop unreleased / presale sets (e.g. ME07). **Keep Delta Reign** (released 2026-11-06). Set controls absorb a whole-set "new set" premium; also report results with and without it.
- **Multi-Pokémon cards:** use the most popular Pokémon on the card (or drop them if there are few; decide once we see the count).
- **Hand labels** are one person's judgement, so report "agreement with my labels", not "accuracy".
- Never invent numbers. Danny writes parts himself with guidance and must be able to explain every step. Never commit card text, images, raw data or `.env`.

## Version 2 (only if wanted later)

The 2024 pairwise poll (thomasgamedocs.com, all 1,025 Pokémon) as a robustness check and a "2019 vs 2024 popularity" comparison; the 2020 official vote check; Google Trends; extending to all rarities; an LLM name tagger vs the regex baseline.

## Resume bullets (placeholders; fill in only with real results)

- Tested what drives Pokémon card prices across [N] Illustration Rare / Special Illustration Rare cards with a log-price regression, separating popularity, nostalgia and art effects
- Built a vision-LLM art tagger reaching [X]% agreement with [N] hand labels per tag
- Shipped a Streamlit app that estimates a card's price from a photo, using the LLM tags and the fitted model

## Decision log

- 2026-11-22: Limitless API key requested; no response. That plan was dropped.
- 2026-11-26: Stage 0 done (git, `.venv` Python 3.12, folders, `.gitignore`, `.env`, `requirements.txt`). Catalog downloaded: 222 sets, 33,109 products.
- 2026-11-26: considered pack EV, the Charizard premium alone, player vs collector value, and the snap-a-card app; settled on the popularity / nostalgia / art question.
- 2026-11-30: Version 1 scope agreed: IR/SIR only; regex for names; vision art tagger is the LLM step; 2019 survey only; Streamlit app (charts + predictor) as the shipped part. Old plans moved to `archive/PLAN_old.md`.
