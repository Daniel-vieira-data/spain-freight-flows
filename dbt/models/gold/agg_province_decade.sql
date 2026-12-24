-- Ten years of change per province. Three-year averages, because each year is a survey estimate with noise.
with latest as (
    select max(year) as year from {{ ref('fct_province_year') }}
),

periods as (
    select
        f.province_code,
        avg(f.loaded_kt) filter (where f.year between l.year - 12 and l.year - 10) as loaded_before_kt,
        avg(f.loaded_kt) filter (where f.year between l.year - 2 and l.year) as loaded_now_kt,
        avg(f.warehouse_loaded_kt) filter (where f.year between l.year - 12 and l.year - 10) as warehouse_before_kt,
        avg(f.warehouse_loaded_kt) filter (where f.year between l.year - 2 and l.year) as warehouse_now_kt,
        sum(f.warehouse_groups_missing) filter (
            where f.year between l.year - 12 and l.year - 10 or f.year between l.year - 2 and l.year
        ) as warehouse_figures_withheld
    from {{ ref('fct_province_year') }} as f
    cross join latest as l
    group by f.province_code
)

select
    province_code,
    loaded_before_kt,
    loaded_now_kt,
    loaded_now_kt - loaded_before_kt as loaded_change_kt,
    loaded_now_kt / loaded_before_kt - 1 as loaded_change,
    warehouse_before_kt,
    warehouse_now_kt,
    warehouse_now_kt - warehouse_before_kt as warehouse_change_kt,
    warehouse_now_kt / warehouse_before_kt - 1 as warehouse_change,
    warehouse_figures_withheld
from periods
