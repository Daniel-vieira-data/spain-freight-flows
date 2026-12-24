{# Read every yearly CSV of one source. Types are fixed here so a surprise in the source fails loudly. #}
{% macro read_bronze(source_name) -%}
    read_csv(
        '{{ var("bronze_dir") }}/{{ source_name }}/*.csv',
        header = true,
        union_by_name = true,
        filename = true,
        types = {'geo': 'VARCHAR', 'TIME_PERIOD': 'INTEGER', 'OBS_VALUE': 'DOUBLE', 'OBS_FLAG': 'VARCHAR'}
    )
{%- endmacro %}
