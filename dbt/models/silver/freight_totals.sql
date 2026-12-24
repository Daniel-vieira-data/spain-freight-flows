-- The published total is kept apart: adding it to its own parts would count every tonne twice.
select province_code, year, direction, thousand_tonnes
from {{ ref('stg_freight') }}
where goods_code = 'TOTAL'
