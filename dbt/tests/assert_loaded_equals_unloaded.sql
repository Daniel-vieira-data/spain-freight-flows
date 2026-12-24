-- National trips start and end in Spain, so both totals must match every year.
-- They come from two separate datasets; 0.1% covers rounding to thousand tonnes.
select
    year,
    sum(thousand_tonnes) filter (where direction = 'loaded') as loaded,
    sum(thousand_tonnes) filter (where direction = 'unloaded') as unloaded
from {{ ref('freight_totals') }}
group by year
having loaded is null or unloaded is null or abs(loaded - unloaded) > 0.001 * loaded
