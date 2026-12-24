"""The Eurostat datasets this project reads and how to ask for them."""

import csv
from dataclasses import dataclass
from pathlib import Path

BASE_URL = "https://ec.europa.eu/eurostat/api/dissemination/sdmx/2.1/data"
PROVINCES_SEED = Path(__file__).resolve().parent.parent / "dbt" / "seeds" / "provinces.csv"


@dataclass(frozen=True)
class Source:
    name: str
    dataset: str
    key: str  # SDMX key: one slot per dimension, an empty slot means "all"
    first_year: int

    def url(self, geos: list[str], query: str) -> str:
        return f"{BASE_URL}/{self.dataset}/{self.key.format(geo='+'.join(geos))}?format=SDMX-CSV&{query}"


SOURCES = [
    Source("loaded", "road_go_na_rl3g", "A..THS_T.{geo}", 2008),
    Source("unloaded", "road_go_na_ru3g", "A..THS_T.{geo}", 2008),
    Source("population", "demo_r_pjangrp3", "A.T.NR.TOTAL.{geo}", 2014),
]


def province_codes(path: Path = PROVINCES_SEED) -> list[str]:
    """NUTS 3 codes to request. The dbt seed is the single list for the whole project."""
    with path.open(encoding="utf-8", newline="") as file:
        return [row["province_code"] for row in csv.DictReader(file)]
