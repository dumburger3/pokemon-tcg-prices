# Older plans (archived 2026-11-30, kept for history only)


## Plan revised 2026-11-26 evening (superseded by PLAN.md)

**Title:** What makes a Pokémon card expensive: nostalgia, popularity, or the art?

Everything below this section is older background. The rotation study, play-vs-price, pack EV and the "snap a card" app idea are all **dropped** (Danny isn't interested in the rotation angle, the Limitless key is unlikely, and card-scanner apps already exist).

### The question

Take two Pokémon cards of the same rarity from the same set. Why does one cost $3 and the other $80? Test three explanations, each as a hypothesis:

1. **Popularity:** do fan-favorite Pokémon cost more? (H0: fan votes have no relationship with price once rarity and set are controlled for.)
2. **Nostalgia:** do Pokémon from older generations (Gen 1, and Gen 4 / Diamond & Pearl) carry a premium beyond their popularity?
3. **Art:** do certain kinds of artwork sell for more (full scene vs plain background, Pokémon small in a scene vs filling the card, other Pokémon or a trainer in the art)?

### Data (all checked 2026-11-26)

| Source | What it gives | Checked |
|---|---|---|
| tcgcsv catalog (already downloaded in `data/raw/catalog/`) | Card name, set, rarity, number, `imageUrl` | 5,128 Pokémon cards across 27 Scarlet & Violet / Mega Evolution sets. 698 are Illustration Rare or Special Illustration Rare, the art-focused rarities. |
| tcgcsv prices, one recent day | `marketPrice` per productId + subTypeName | Fields confirmed on the live endpoint. History isn't needed for this question. |
| Card images | TCGplayer CDN. `imageUrl` ends in `_200w.jpg`; replacing that with `_in_1000x1000.jpg` gives a large version (returned 200 in testing) | Use them for LLM tagging only. Never commit images to the repo. |
| **Popularity, main measure:** 2019 r/pokemon "favourite Pokémon" survey (u/mamamia1001, about 52,800 responses) | Votes for each of 809 Pokémon (Gen 1–7). Taken before the 2020–21 card boom | Raw responses: the public Google Sheet linked in the Reddit results post. Ranked CSV with votes and generation: `github.com/arturomoncadatorres/favorite-pokemon`, `data/df_ranked.csv` (809 rows). Both downloaded and confirmed. Credit both in the README. |
| **Popularity, robustness measure:** Thomas Game Docs pairwise poll, `https://thomasgamedocs.com/pokemon/` (late 2024, about 1.6M votes, voters pick between two random Pokémon) | Win % for **all 1,025 Pokémon, Gen 1–9**. Top: Umbreon 79.5%, Mimikyu 79.2%, Sylveon 78%. Charizard is only #102 (67.5%) | Checked 2026-11-26: one HTML table, all 1,025 rows parse cleanly. No vote counts and no date on the page, so cite the news coverage for the date and size. Scrape it once, cache the HTML, credit the site, and commit only derived columns. |
| Robustness check | Official 2020 "Pokémon of the Year" vote: top-30 ranking only (Greninja 1st, about 140k votes) | Use it only to check that the 2019 top Pokémon also rank high in 2020. Not used in the model. |

**Why the 2019 survey is the main measure:**
- **It asks the right question.** "What is your one favourite?" measures devoted fans, and devoted fans are the ones who pay up for a chase card.
- **It predates the card boom.** The 2020–21 boom made some Pokémon famous partly *because* their cards got expensive (Umbreon after the Evolving Skies alt art). A 2024 poll could be measuring card hype, so popularity → price would be partly price → popularity. The 2019 survey can't be affected by that.
- **Its limits:** no Gen 8–9 Pokémon, so the main model covers only the ~73% of cards showing Gen 1–7 Pokémon (state this plainly). Vote counts are very lopsided (many Pokémon have a handful of votes or none), so use log(votes + 1) or ranks, not raw counts.

**The pairwise poll's role:** a robustness check on all cards, Gen 8–9 included. If popularity still predicts price there, the result isn't just a Gen 1–7 quirk. On the cards both cover, also compare **which measure predicts price better**. They disagree a lot (Charizard is #1 in the 2019 survey but #102 in the pairwise poll). If the 2024 poll predicts better, that hints the card boom shaped how fans see these Pokémon.

**Optional extra measure:** Google Trends search interest (recent, all Pokémon). Only add it if time allows. The `pytrends` library is unofficial and rate-limited, it compares at most 5 terms at a time (so you need an anchor term to put everything on one scale), and some names are ambiguous (Mew, Ditto, Onix).

**Survey bias:** Reddit voters skew toward adult fans, who are also the people buying expensive cards. That arguably makes the survey a better fit for this question, but say so in the README.

### The LLM step (two jobs, both measured)

1. **Pokémon tagger (text):** card name → the Pokémon species. It handles "ex", "Mega X", "Team Rocket's X", "Iono's X", Alolan/Galarian/Hisuian/Paldean forms, and multi-Pokémon cards. Compare it with a regex baseline on about 100 hand-labeled cards. (This was the previous plan's LLM step; it's still needed.)
2. **Art tagger (vision, the main LLM step):** card image → fixed JSON tags:
   - `background`: plain / scene
   - `pokemon_size`: fills card / medium / small in scene
   - `other_pokemon_in_art`: bool
   - `trainer_in_art`: bool
   - `mood`: calm / action (optional; drop it if hand labels disagree with each other)

   Run it on the 698 Illustration Rare / Special Illustration Rare cards. Hand-label about 150 of them first, without looking at the LLM output, then report per-tag agreement. Keep only tags that are objective enough to label consistently.

Cost check: test 20 images first and note the actual cost before running all ~700. Cache every response. API key in `.env`.

### Analysis

- **Outcome:** log(marketPrice). Card prices are heavily skewed, and on a log scale each coefficient reads as a % premium.
- **Model:** linear regression with set and rarity controls (fixed effects), plus popularity (log(2019 votes + 1)), generation, and the art tags; fit on Gen 1–7 cards. Refit with pairwise win % on all cards as the robustness check. Report coefficients with confidence intervals and p-values. Each of the three hypotheses is a significance test on its coefficients.
- **Sanity checks:** Scarlet & Violet 151 is an all-Gen-1 set, so compare it with the regular sets for a quick nostalgia check. Also look at the residuals: which cards does the model miss most, and why?
- **Honest framing:** this explains price drivers. It doesn't call cards over- or under-priced.

### Steps

| # | Step | Output | Status |
|---|---|---|---|
| 1 | Card catalog: SV/ME-era Pokémon singles (flatten `extendedData`, drop sealed and Trainer cards) | `cards.parquet` | Download done; Danny writing `src/build_catalog.py` |
| 2 | Prices: one recent day's archive; choose one printing per card (document the rule) | `prices_latest.parquet` | To do |
| 3 | Pokémon tagger plus regex baseline; join 2019 survey votes (main), pairwise win % (robustness) and generation | `card_pokemon.parquet`, accuracy table | To do |
| 4 | Art tagger: hand-label ~150 first, then the LLM on ~700; agreement table | `card_art_tags.parquet`, agreement table | To do |
| 5 | Regression and hypothesis tests; 3–4 charts (price vs votes, premium by generation, premium by art tag) | Tables and charts | To do |
| 6 | README write-up (optional small Streamlit chart page last, only if time allows) | Finished project | To do |

### Resume bullets (placeholders; fill in only with real results)

- Tested what drives Pokémon card prices across [N] cards, using log-price regression with set and rarity controls to measure popularity, nostalgia and art premiums
- Built a vision-LLM art tagger for [N] card images, reaching [X]% agreement with [N] hand labels per tag
- Joined [N] fan-survey votes to card prices, finding [finding, e.g. "a 10× more popular Pokémon commands a Y% premium"]

**Rules that still apply:** never invent numbers; Danny writes parts himself with guidance; never commit card text, images or raw data.

---

## Why this project exists

- **The resume gap.** Danny's current projects (Citi Bike, Billboard lyrics, SpaceX/IBM capstone, loan predictor) have no LLM-centered work, and many data internship postings now ask for LLM/AI experience. This project adds a real LLM step whose accuracy is **measured**, so it can be claimed and defended in interviews without overstating skills.
- **Fast to finish.** All the price data can be downloaded today (almost 3 years of daily prices). There's no collector to run for weeks like the Citi Bike project. The goal is to have it on the resume as soon as possible.
- **A topic that stands out.** Sports analytics and Citi Bike are common portfolio topics, and a recruiter sees the topic before the question. A previous plan (NBA fantasy injuries, `..\nba-fantasy-injury\PLAN.md`) was set aside for that reason. Collectible-card pricing comes across as **market / pricing analytics**, which fits marketplace, e-commerce and fintech roles.
- **Personal connection.** Pokémon has been part of Danny's life since childhood. Diamond & Pearl was his main game, and he bought fake $1 packs from the dollar store as a kid. He follows the TCG world (trades, vendors, collecting content) but doesn't collect now because of cost. That's a natural interview opener and helps him sanity-check the data.

## The question

**Are Pokémon cards that see more tournament play worth more, and how much of a card's price comes from players versus collectors?**

1. **Play vs price (core).** From Feb 2024 to now, do cards that show up more often in tournament decklists cost more, compared with similar cards (same rarity, set age, card type)? When a card's usage rises or falls, does its price follow?
2. **The April 2026 rotation (core).** Standard, the main competitive format, only allows recent cards. Each card has a regulation-mark letter printed on it (G, H, I, J…), and about once a year the oldest letter leaves Standard. The Pokémon Company announced on **Jan 9, 2026** that all **"G"** cards would leave Standard. That took effect in Pokémon TCG Live on **Mar 26, 2026** and in in-person events on **Apr 10, 2026**. After that date the cards can still be collected but not played. This is a clean before-and-after test: if a strong card's price came from players, it should fall around those dates. If collectors were carrying it, it should hold.
3. **Collector vs player premium (bonus, built into Q1).** The same card is often printed several ways: a regular version and fancier alt-art or special-rarity versions. They play identically, so comparing the price gap between versions of heavily played and unplayed cards separates "needed for decks" from "pretty to own".
4. **LLM card reader (core LLM layer).** An LLM reads each card's rules text and returns structured fields (draws cards, searches deck, accelerates energy, damage, conditions…). Accuracy is measured against hand labels and a keyword baseline. The fields are used as controls and as an extra signal of what makes a card playable.

## Decision log

- **2026-11-26: going with the fallback.** No response to the Limitless key request, so the project uses the fallback questions below (pack EV / sealed value, and the "Charizard premium"). Stages 0–3 are unchanged. Stages 4–6 are replaced by the fallback analyses. A partial rotation study (G cards vs H/I cards around the 2026 dates, without a "played" label) is still possible from price data alone and can be added as a stretch goal. If the key ever arrives, Q1/Q2 can be revived.
- **2026-11-26: Stage 0 done.** git repo, `.venv` (Python 3.12), folders, `.gitignore`, `.env`, `requirements.txt`. 7-Zip isn't installed, so archives are read with `py7zr`. A test archive (2024-02-08, 2.1 MB) has 385 Pokémon entries under `3/`. The price JSON matches the fields in the plan.
- **2026-11-26: the rotation stretch goal is saved for last,** after the fallback analyses are done.
- **New open item: pull-rate data.** tcgcsv has prices, not pull rates. Pack EV needs per-set pull rates by rarity from another source (community pull-rate studies or published articles). Find and document one before the analysis stage.
- **Stage 1 finding:** `extendedData` has no regulation mark (fields: Number, Rarity, Card Type, HP, Stage, Attack 1/2, Weakness, Resistance, RetreatCost, CardText, UPC). Map marks by set. Sealed products have `UPC` and no `Number`.

## Fallback plan (now the main plan; see the decision log)

Q1 and the "played" labels in Q2 need tournament decklists from the Limitless TCG API, which requires an approved key. If it doesn't come in time, switch to these questions, which use **only the price data** already being downloaded, so no work is lost:

- **Is opening packs worth it?** Compare a booster box's expected value (the price of each rarity × its pull rate) with the sealed box price over time. Does sealed product gain value after printing stops?
- **The "Charizard premium."** Does the Pokémon pictured add price beyond rarity and set? Use popularity data (Google Trends, official popularity polls). The LLM could tag the subject and art type.

## Data sources (checked 2026-11-21)

| Source | What it gives | Status / rules |
|---|---|---|
| **tcgcsv.com price archive**, `https://tcgcsv.com/archive/tcgplayer/prices-YYYY-MM-DD.ppmd.7z` | Daily TCGplayer prices for every product (cards and sealed), **Feb 8, 2024 onward** | Each file is 7-Zip (PPMd) and about 2–4 MB, about 1 GB total. When extracted, Pokémon is category `3`: `YYYY-MM-DD/3/{groupId}/prices`. Fields: `productId`, `subTypeName` (Normal / Holofoil / Reverse Holofoil; the key is productId + subTypeName), `lowPrice`, `midPrice`, `highPrice` (unreliable, so ignore it), `marketPrice` (can be null for low-volume cards), `directLowPrice`. **Archives never change, so download each day exactly once.** |
| **tcgcsv.com current catalog**, `https://tcgcsv.com/tcgplayer/3/groups`, then `/tcgplayer/3/{groupId}/products` | Sets (groups) and products. Product `extendedData` holds card text, rarity, number, card type, HP, stage, attacks, weakness, retreat cost | Updated once a day (~20:00 UTC). Use a custom User-Agent (e.g. `pokemon-tcg-prices/0.1`), sleep about 0.25 s between requests, and stay far under the 10,000 requests/day ban threshold. Not every field is guaranteed, so sample some products to see what exists. A thank-you link to TCGCSV in the README is appreciated. |
| **Limitless TCG API**, docs: `https://docs.limitlesstcg.com/developer` | Tournaments, standings, **decklists** | **Needs an approved access key** (requested 2026-11-22). Send it as an `X-Access-Key` header. Check the docs for rate limits once approved. **Don't republish raw decklists**: publish only aggregated usage and results, and credit and link Limitless. |
| **Regulation marks** (which cards are G / H / I / J) | Needed for the rotation study | **Still to confirm.** It may not be in tcgcsv's `extendedData`. Options: map by set (each set has one main mark, and Bulbapedia's Standard-format pages list them), or a card database API. Decide in Stage 1. |
| **Rotation dates** | Jan 9, 2026 announcement; Mar 26 TCG Live; Apr 10 in-person | From the Pokémon Company announcement as reported by PokéGuardian and Bulbapedia's "2026–27 Standard format" page. Confirm on pokemon.com before the write-up. |

**Copyright and politeness:** card text and images belong to The Pokémon Company. Never commit raw card text dumps, images or raw decklists to the public repo. Commit code, derived fields and results. Cache every download and never fetch the same thing twice.

## Folder layout

```
pokemon-tcg-prices/
  PLAN.md
  README.md            # write-up at the end
  .env                 # API keys (Limitless, LLM), never committed
  .gitignore           # data/raw, data/interim, .env, .venv
  data/
    raw/               # 7z archives, catalog JSON, API responses (gitignored)
    interim/           # extracted Pokémon-only price files, parsed products
    processed/         # cards.parquet, prices.parquet, usage.parquet, analysis tables
  src/                 # download, parse, LLM extraction, matching, analysis scripts
  notebooks/           # exploration and charts
  labels/              # hand-labeled cards for the LLM accuracy test
  tests/               # data quality checks
```

## Build stages (part-time, about 2 weeks for the core)

| # | Stage | Output | Needs Limitless key? | Rough time |
|---|---|---|---|---|
| 0 | **Setup:** git repo, Python virtual environment, folder layout, `.gitignore`, `.env`; install pandas, pyarrow, requests, py7zr (or the 7-Zip app) | Empty project that runs | No | 0.5 day |
| 1 | **Card catalog:** download Pokémon groups and products once, flatten `extendedData` into columns, tell singles apart from sealed products, attach regulation marks (decide the source here) | `cards.parquet`, `sealed.parquet`, field-coverage report | No | 1 day |
| 2 | **Price history:** download every daily archive since 2024-02-08 (once each, paced), keep only category 3, stack into one long table: date, productId, subType, market, low, mid | `prices.parquet` plus a missing-days / null-price report | No | 1–1.5 days |
| 3 | **LLM card reader:** define a fixed output schema, write a keyword baseline, hand-label about 150 cards, run the LLM on all Standard-era cards, compare accuracy | `card_features.parquet` plus an accuracy table (LLM vs keywords) | No | 2 days |
| 4 | **Tournament usage:** pull Standard tournaments since Feb 2024 with decklists, count each card's share of decks per month (overall and in top placings), match Limitless card IDs (set code + number) to tcgcsv productIds, and group reprints of the same card | `usage.parquet` plus an unmatched-card report | **Yes** | 1.5–2 days |
| 5 | **Analysis Q1 and Q3:** usage vs price with controls (rarity, set age, card type, LLM features); within-card changes over time; alt-art vs regular price gap for played vs unplayed cards | Charts plus regression / summary tables | Yes (or fallback) | 2 days |
| 6 | **Analysis Q2, rotation:** G cards that were played vs G cards that weren't vs similar H/I cards that stayed legal; price paths from Dec 2025 to Jun 2026 marked at Jan 9 / Mar 26 / Apr 10 (difference-in-differences style) | Event-study chart plus a table of effects | Partly (the "played" label) | 1–1.5 days |
| 7 | **Write-up:** README with the question, data, method, findings, charts, the LLM accuracy table and limitations; public GitHub repo | Finished project | No | 1 day |

Stages 0–3 need no key and can start immediately. If the key never comes, Stages 4–6 are replaced by the fallback questions above, built on Stages 1–3.

## The LLM step in detail

- **Input:** one card's rules text and attack text, from `extendedData`.
- **Output (fixed JSON schema, draft):** `draws_cards` (bool / count), `searches_deck` (bool), `energy_acceleration` (bool), `max_damage` (int), `damage_is_conditional` (bool), `heals` (bool), `disrupts_opponent` (bool, e.g. hand or board disruption), `ability_type` (none / ability / tera / other). Finalize after reading real card text in Stage 1.
- **Evaluation:** hand-label about 150 cards spread across card types. Report per-field accuracy for the LLM vs a keyword / regex baseline. Report honestly where the LLM is worse.
- **Model and cost:** a small, cheap model via API (e.g. a Claude Haiku-class model). Check current pricing at setup time; a few thousand cards should cost very little. The API key lives in `.env` and is never committed. Cache every response so a card is sent only once.

## Data quality checks (make them visible in the README)

- Archive coverage: every date from 2024-02-08 to the end date is present, or listed as missing.
- `marketPrice` null rate by rarity and set; decide and document how nulls are handled (drop, or fall back to `lowPrice`).
- productId + subTypeName is unique per day.
- Every card in the analysis has a regulation mark; list the exceptions.
- Limitless-to-tcgcsv match rate (target close to 100%, with a manual override table); unmatched cards listed.
- Hand-check about 20 cards' prices against TCGplayer's site for a few dates.
- LLM output always parses into the schema; count retries and failures.

## Open decisions

- Regulation-mark source (Stage 1).
- Which price to use: `marketPrice` as primary, with `lowPrice` as a robustness check?
- How to treat reprints: analyze per printing, or per card using the cheapest printing?
- "Played" threshold: a share of all decks, or only top-8 / top-16 placings?
- Date range end: through the latest archive day available when Stage 2 runs.

## Resume bullets (fill in real numbers only when you have them)

- Built a pipeline over [N] days of TCGplayer price history for [N] Pokémon cards, validating coverage and null prices across [N]M+ daily price records
- Used an LLM to extract [N] gameplay mechanics from card text into a fixed schema, reaching [X]% accuracy on [N] hand-labeled cards vs [Y]% for a keyword baseline
- Matched [N] tournament decklists to price data and found [finding, e.g. how much more heavily played cards cost than similar unplayed ones]
- Measured the April 2026 Standard rotation's effect on prices, finding [finding] for rotated cards that were played vs unplayed, compared with cards that stayed legal

## Working notes (for whoever picks this up)

- Danny wants to understand and be able to explain every step in interviews: explain code before or while writing it, and prefer him writing parts himself with guidance.
- Never invent results or numbers; findings come from the data only. Bullets stay as placeholders until real results exist.
- Keep scope tight: Stages 0–3 first (no key needed), then 4–6. Fallback questions only if the Limitless key doesn't arrive.
- Recommended setup: Claude Code in VS Code, opened on this folder. Claude's memory is kept per folder, so this file is the source of context. Start new sessions with "read PLAN.md".
- Limitless API key requested 2026-11-22 (access key, project name `pokemon-tcg-price-study`).
