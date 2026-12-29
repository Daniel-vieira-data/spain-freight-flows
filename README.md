# Spain Freight Flows

[![CI](https://github.com/Daniel-vieira-data/spain-freight-flows/actions/workflows/ci.yml/badge.svg)](https://github.com/Daniel-vieira-data/spain-freight-flows/actions/workflows/ci.yml)

**Which Spanish provinces are growing as logistics hubs?** A data pipeline that downloads road freight by province from Eurostat, models and tests it with dbt, and builds a page that answers the question.

![Spain Freight Flows](docs/img/site_top.png)

## What the data says (2023–2025 against 2013–2015)

- **Warehouse goods grew faster than freight as a whole:** 49% more tonnes loaded, against 38% for all goods. Warehouse goods here are food and drink, machinery and electronics, parcels and mixed loads.
- **Growth is concentrated.** Valencia, Barcelona and Madrid added 37.3 million tonnes of warehouse goods a year between them, 32% of the national increase.
- **Parcels tripled in Toledo**, from 0.63 to 1.97 million tonnes a year. In Spain they grew 83%.
- **Total weight is misleading.** Quarry products are the heaviest goods loaded in Toledo, and they say little about logistics. That is why the page separates warehouse goods.

## How it works

```mermaid
flowchart LR
    A[Eurostat API<br/>loaded, unloaded, population] --> B[extract<br/>retries, only missing<br/>and recent years]
    B --> C[(bronze<br/>one CSV per year)]
    C --> D[dbt on DuckDB<br/>staging, silver, gold]
    D --> E{32 data tests}
    E -->|pass| F[static page]
    E -->|fail| G[stop: page<br/>not rebuilt]
```

| Layer | Contents |
|---|---|
| **Bronze** | Each Eurostat response unchanged: `data/bronze/<source>/<year>.csv`. |
| **Staging** | Views that read the files with fixed types and keep the source file name. |
| **Silver** | `freight_totals` and `freight_by_goods` (kept apart so nothing is counted twice), `population`, and seeds with province and goods names. |
| **Gold** | `fct_freight` (province, year, goods), `fct_province_year`, `agg_province_decade`, `dim_province`, `dim_goods`. |

## Engineering choices

- **Incremental and idempotent extraction.** The first run writes 48 files and later runs write 6: missing years plus the latest two. [ADR 0003](docs/adr/0003-yearly-bronze-files.md)
- **A reconciliation test between two datasets.** National trips start and end in Spain, so tonnes loaded must equal tonnes unloaded. In 2025 they differ by 35 thousand in 1,580 million.
- **Withheld is not zero.** Eurostat hides figures based on too few lorries. They stay as flagged nulls, and a test fails if a value is missing without that flag. [ADR 0005](docs/adr/0005-withheld-figures.md)
- **The gate itself is tested.** CI builds the project on synthetic data, then on data that does not balance, and checks that the second build fails.
- **Sized to the problem.** Under 50,000 rows run in seconds on DuckDB, with no cluster and no cost. [ADR 0002](docs/adr/0002-duckdb-and-dbt.md)

All decisions: [docs/adr](docs/adr/README.md). Real failures and their fixes: [docs/incidents.md](docs/incidents.md).

## Run it

Requirements: Python 3.13. No keys or accounts.

```bash
git clone https://github.com/Daniel-vieira-data/spain-freight-flows.git
cd spain-freight-flows
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt

python scripts/run_pipeline.py     # then open site/index.html
python -m pytest -q
```

## Project structure

```
pipeline/           extract, run dbt, build the page
dbt/                staging, silver and gold models, seeds and data tests
sql/exploration/    queries used to understand the source
scripts/            run_pipeline.py: the whole run, exit code 1 on failure
tests/              unit tests and end-to-end tests on synthetic data
docs/adr/           architecture decision records
docs/incidents.md   real failures, their cause and fix
.github/workflows/  CI on every push, weekly run that publishes the page
```

## Limits

- Survey estimates: small provinces move a lot from one year to the next.
- National road trips by lorries registered in Spain. No international trips, foreign lorries, rail or ports.
- "Warehouse goods" is this project's own classification. [ADR 0004](docs/adr/0004-warehouse-goods.md)

## Source

[Eurostat](https://ec.europa.eu/eurostat): `road_go_na_rl3g`, `road_go_na_ru3g` and `demo_r_pjangrp3`.
