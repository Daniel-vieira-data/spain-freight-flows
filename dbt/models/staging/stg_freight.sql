-- Loaded and unloaded tonnes come from two datasets with the same shape: stack them with a direction.
{% for direction in ['loaded', 'unloaded'] %}
select
    geo as province_code,
    TIME_PERIOD as year,
    nst07 as goods_code,
    '{{ direction }}' as direction,
    OBS_VALUE as thousand_tonnes,
    OBS_FLAG as flag,
    filename as source_file
from {{ read_bronze(direction) }}
{% if not loop.last %}union all{% endif %}
{% endfor %}
