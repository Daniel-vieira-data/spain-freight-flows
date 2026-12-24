-- A bronze file that was never downloaded shows up here as a gap between years.
select min(year) as first_year, max(year) as last_year, count(distinct year) as years
from {{ ref('freight_totals') }}
having years <> last_year - first_year + 1
