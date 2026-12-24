"""Extract: one CSV per source and year, exactly as Eurostat sends it (bronze)."""

import csv
import io
import logging
from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from pipeline.http import FetchError, fetch_text
from pipeline.sources import SOURCES, Source, province_codes

logger = logging.getLogger(__name__)

REFRESH_YEARS = 2  # recent years are always requested again: Eurostat revises them
REQUIRED_COLUMNS = {"geo", "TIME_PERIOD", "OBS_VALUE"}


def years_to_fetch(first: int, latest: int, existing: set[int], refresh: int = REFRESH_YEARS) -> list[int]:
    """Years missing from bronze, plus the most recent ones."""
    return [year for year in range(first, latest + 1) if year not in existing or year > latest - refresh]


def parse_years(text: str, url: str) -> set[int]:
    """Check that the response is the CSV we expect and return the years in it."""
    reader = csv.DictReader(io.StringIO(text))
    if not REQUIRED_COLUMNS <= set(reader.fieldnames or []):
        raise FetchError(f"Unexpected columns {reader.fieldnames} from {url}")
    return {int(row["TIME_PERIOD"]) for row in reader}


def write_atomic(path: Path, text: str) -> None:
    """Write to a temporary file and rename it: a crash never leaves half a file."""
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(".tmp")
    temporary.write_text(text, encoding="utf-8", newline="")
    temporary.replace(path)


def ingest_source(source: Source, bronze_dir: Path, geos: list[str], fetch: Callable[[str], str]) -> int:
    """Bring one source up to date. Returns the number of files written."""
    url = source.url(geos, "lastNObservations=1")
    published = parse_years(fetch(url), url)
    if not published:
        raise FetchError(f"No data published for {source.dataset}")
    latest = max(published)

    folder = bronze_dir / source.name
    existing = {int(path.stem) for path in folder.glob("*.csv")}
    years = years_to_fetch(source.first_year, latest, existing)
    for year in years:
        url = source.url(geos, f"startPeriod={year}&endPeriod={year}")
        text = fetch(url)
        if parse_years(text, url) != {year}:
            raise FetchError(f"Expected only {year} from {url}")
        write_atomic(folder / f"{year}.csv", text)
    logger.info("%s: %d files written, latest year %d", source.name, len(years), latest)
    return len(years)


def ingest(bronze_dir: Path, fetch: Callable[[str], str] = fetch_text) -> int:
    """Bring every source up to date, one thread per source."""
    geos = province_codes()
    with ThreadPoolExecutor(max_workers=len(SOURCES)) as pool:
        return sum(pool.map(lambda source: ingest_source(source, bronze_dir, geos, fetch), SOURCES))
