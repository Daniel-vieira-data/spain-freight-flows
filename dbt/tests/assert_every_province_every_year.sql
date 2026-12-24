-- Every province has a total in every year and direction. The only known gap: Eurostat withheld
-- El Hierro loaded in 2012 as unreliable.
with expected as (
    select p.province_code, y.year, d.direction
    from {{ ref('provinces') }} as p
    cross join (select distinct year from {{ ref('freight_totals') }}) as y
    cross join (values ('loaded'), ('unloaded')) as d (direction)
)

select e.*
from expected as e
left join {{ ref('freight_totals') }} as t using (province_code, year, direction)
where t.thousand_tonnes is null
    and not (e.province_code = 'ES703' and e.year = 2012 and e.direction = 'loaded')
