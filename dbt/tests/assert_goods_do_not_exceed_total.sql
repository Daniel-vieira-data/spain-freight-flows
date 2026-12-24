-- Groups may add up to less than the total (unpublished figures), never to more.
-- Each of the 21 groups is rounded to a unit, hence the tolerance of 11.
select g.province_code, g.year, g.direction, sum(g.thousand_tonnes) as groups_sum, any_value(t.thousand_tonnes) as total
from {{ ref('freight_by_goods') }} as g
inner join {{ ref('freight_totals') }} as t using (province_code, year, direction)
group by g.province_code, g.year, g.direction
having groups_sum > total + 11
