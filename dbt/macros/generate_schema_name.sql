{# Use the schema name as written (gold), instead of dbt's default prefix (main_gold). #}
{% macro generate_schema_name(custom_schema_name, node) -%}
    {{ custom_schema_name | trim if custom_schema_name else target.schema }}
{%- endmacro %}
