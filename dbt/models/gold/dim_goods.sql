-- Warehouse goods are the ones stored, picked and re-shipped, unlike sand or cement that go site to site.
select
    goods_code,
    goods_group,
    goods_code in ('GT04', 'GT11', 'GT15', 'GT18') as is_warehouse_goods
from {{ ref('goods_groups') }}
