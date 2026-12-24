-- A figure may be missing only when Eurostat says it withheld it, and a withheld one carries no value.
select *
from {{ ref('freight_by_goods') }}
where (thousand_tonnes is null) <> is_withheld
