"""End to end on synthetic files: good data builds the page, broken data stops the pipeline."""

import csv
from datetime import date
from pathlib import Path

import duckdb
import pytest

from pipeline.site import build_site, render
from pipeline.sources import province_codes
from pipeline.transform import dbt_build

DBT_DIR = Path(__file__).resolve().parent.parent / "dbt"
LATEST = date.today().year - 1
YEARS = range(LATEST - 12, LATEST + 1)


def write_bronze(folder: Path, unloaded_factor: float = 1.0) -> None:
    """Every province loads 10 of food, 5 of parcels and 85 of quarry products. The last 3 years double."""
    for source in ("loaded", "unloaded", "population"):
        for year in YEARS:
            path = folder / source / f"{year}.csv"
            path.parent.mkdir(parents=True, exist_ok=True)
            with path.open("w", encoding="utf-8", newline="") as file:
                writer = csv.writer(file)
                if source == "population":
                    writer.writerow(["geo", "TIME_PERIOD", "OBS_VALUE", "OBS_FLAG"])
                    writer.writerows([code, year, 1000, ""] for code in province_codes())
                    continue
                factor = (2 if year > LATEST - 3 else 1) * (unloaded_factor if source == "unloaded" else 1)
                writer.writerow(["nst07", "geo", "TIME_PERIOD", "OBS_VALUE", "OBS_FLAG"])
                for code in province_codes():
                    for goods, value in {"TOTAL": 100, "GT04": 10, "GT15": 5, "GT03": 85}.items():
                        writer.writerow([goods, code, year, value * factor, ""])
                    writer.writerow(["GT02", code, year, "", "u"])


def test_good_data_builds_gold_and_the_page(tmp_path):
    write_bronze(tmp_path / "bronze")
    database = tmp_path / "test.duckdb"
    assert dbt_build(DBT_DIR, tmp_path / "bronze", database)

    with duckdb.connect(str(database), read_only=True) as connection:
        query = "select count(*), count(distinct province_code) from gold.fct_province_year"
        assert connection.execute(query).fetchone() == (59 * len(YEARS), 59)
        query = "select distinct loaded_change, warehouse_now_kt from gold.agg_province_decade"
        assert connection.execute(query).fetchall() == [(1.0, 30.0)]
        query = "select distinct loaded_kt from gold.fct_freight where goods_code = 'GT02'"
        assert connection.execute(query).fetchall() == [(None,)]

    page = build_site(database, tmp_path / "site").read_text(encoding="utf-8")
    assert "Toledo" in page and "/*DATA*/null" not in page


def test_unbalanced_data_stops_the_pipeline(tmp_path):
    write_bronze(tmp_path / "bronze", unloaded_factor=0.9)
    assert not dbt_build(DBT_DIR, tmp_path / "bronze", tmp_path / "test.duckdb")


@pytest.mark.parametrize("text", ["</script><script>alert(1)</script>"])
def test_values_cannot_break_out_of_the_script_tag(text):
    assert text not in render({"provinces": [{"name": text}]})
