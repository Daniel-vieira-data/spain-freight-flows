"""Serve: turn the gold tables into one static HTML page."""

import json
from pathlib import Path

import duckdb

TEMPLATE = Path(__file__).with_name("site_template.html")

QUERIES = {
    "provinces": """
        select province_code as code, province as name, region,
               warehouse_before_kt as before, warehouse_now_kt as now,
               warehouse_change_kt as change_kt, warehouse_change as change,
               warehouse_figures_withheld as withheld
        from gold.agg_province_decade join gold.dim_province using (province_code)
        order by province
    """,
    "years": """
        select province_code as code, year, loaded_kt as loaded, unloaded_kt as unloaded
        from gold.fct_province_year order by province_code, year
    """,
    "goods": """
        with latest as (select max(year) as year from gold.fct_freight)
        select province_code as code, goods_group as name, is_warehouse_goods as warehouse,
               avg(loaded_kt) filter (where f.year between l.year - 12 and l.year - 10) as before,
               avg(loaded_kt) filter (where f.year > l.year - 3) as now
        from gold.fct_freight as f join gold.dim_goods using (goods_code) cross join latest as l
        group by all having now is not null order by now desc
    """,
    "spain": """
        select sum(loaded_now_kt) / sum(loaded_before_kt) - 1 as all_change,
               sum(warehouse_now_kt) / sum(warehouse_before_kt) - 1 as warehouse_change,
               (select max(year) from gold.fct_province_year) as latest
        from gold.agg_province_decade
    """,
    "warehouse_groups": """
        select goods_group as name from gold.dim_goods where is_warehouse_goods order by goods_code
    """,
}


def read_gold(database: Path) -> dict[str, list[dict]]:
    with duckdb.connect(str(database), read_only=True) as connection:
        result = {}
        for name, sql in QUERIES.items():
            cursor = connection.execute(sql)
            columns = [column[0] for column in cursor.description]
            result[name] = [dict(zip(columns, row, strict=True)) for row in cursor.fetchall()]
        return result


def render(data: dict[str, list[dict]]) -> str:
    # "<" is escaped so that no value can ever close the script tag.
    payload = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")
    return TEMPLATE.read_text(encoding="utf-8").replace("/*DATA*/null", payload)


def build_site(database: Path, site_dir: Path) -> Path:
    site_dir.mkdir(parents=True, exist_ok=True)
    page = site_dir / "index.html"
    page.write_text(render(read_gold(database)), encoding="utf-8", newline="\n")
    return page
