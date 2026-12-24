"""Run the whole pipeline: extract to bronze, build and test the dbt models, build the page.

Usage:
    python scripts/run_pipeline.py                 # normal run, downloads only what is missing or recent
    python scripts/run_pipeline.py --skip-ingest   # rebuild models and page without calling Eurostat

Exit code 0 when every step succeeded, 1 otherwise, so a scheduler can alert on failure.
"""

import argparse
import logging
import os
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from pipeline.http import FetchError  # noqa: E402
from pipeline.ingest import ingest  # noqa: E402
from pipeline.site import build_site  # noqa: E402
from pipeline.transform import dbt_build  # noqa: E402

logger = logging.getLogger("run_pipeline")


def main() -> int:
    parser = argparse.ArgumentParser(description="Spain Freight Flows pipeline")
    parser.add_argument("--skip-ingest", action="store_true", help="do not call Eurostat")
    args = parser.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)s | %(message)s")

    bronze = Path(os.environ.get("FREIGHT_BRONZE_DIR") or ROOT / "data" / "bronze").resolve()
    database = Path(os.environ.get("FREIGHT_DB") or ROOT / "data" / "freight.duckdb").resolve()
    started = time.monotonic()

    if not args.skip_ingest:
        logger.info("1/3 Extract")
        try:
            ingest(bronze)
        except FetchError as error:
            logger.error("Extraction failed: %s", error)
            return 1

    logger.info("2/3 Transform and test")
    if not dbt_build(ROOT / "dbt", bronze, database):
        logger.error("dbt build failed: the page is not rebuilt")
        return 1

    logger.info("3/3 Build the page")
    page = build_site(database, ROOT / "site")
    logger.info("Done in %.0fs: %s", time.monotonic() - started, page)
    return 0


if __name__ == "__main__":
    sys.exit(main())
