select province_code, year, direction, goods_code, thousand_tonnes, coalesce(flag = 'u', false) as is_withheld
from {{ ref('stg_freight') }}
where goods_code <> 'TOTAL'
