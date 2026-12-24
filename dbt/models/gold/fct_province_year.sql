-- One row per province and year. Everything is aggregated to that grain before joining, so no join multiplies rows.
with totals as (
    select
        province_code,
        year,
        max(thousand_tonnes) filter (where direction = 'loaded') as loaded_kt,
        max(thousand_tonnes) filter (where direction = 'unloaded') as unloaded_kt
    from {{ ref('freight_totals') }}
    group by province_code, year
),

goods as (
    select
        f.province_code,
        f.year,
        sum(f.loaded_kt) as published_loaded_kt,
        sum(f.loaded_kt) filter (where g.is_warehouse_goods) as warehouse_loaded_kt,
        count(*) filter (where g.is_warehouse_goods and f.loaded_kt is null) as warehouse_groups_missing
    from {{ ref('fct_freight') }} as f
    inner join {{ ref('dim_goods') }} as g on f.goods_code = g.goods_code
    group by f.province_code, f.year
)

select
    t.province_code,
    t.year,
    t.loaded_kt,
    t.unloaded_kt,
    t.loaded_kt - t.unloaded_kt as net_loaded_kt,
    g.warehouse_loaded_kt,
    g.warehouse_groups_missing,
    -- What the published groups leave unexplained. Never spread or guessed, only reported.
    greatest(t.loaded_kt - g.published_loaded_kt, 0) as unpublished_loaded_kt,
    p.population,
    t.loaded_kt * 1000 / p.population as loaded_tonnes_per_resident,
    t.loaded_kt / lag(t.loaded_kt) over (partition by t.province_code order by t.year) - 1 as loaded_change_yoy,
    rank() over (partition by t.year order by t.loaded_kt desc nulls last) as loaded_rank
from totals as t
left join goods as g on t.province_code = g.province_code and t.year = g.year
left join {{ ref('population') }} as p on t.province_code = p.province_code and t.year = p.year
