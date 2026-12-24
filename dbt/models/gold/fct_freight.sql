-- One row per province, year and goods group, with both directions side by side.
select
    province_code,
    year,
    goods_code,
    max(thousand_tonnes) filter (where direction = 'loaded') as loaded_kt,
    max(thousand_tonnes) filter (where direction = 'unloaded') as unloaded_kt
from {{ ref('freight_by_goods') }}
group by province_code, year, goods_code
