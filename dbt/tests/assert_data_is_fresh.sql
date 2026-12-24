select max(year) as latest_year
from {{ ref('freight_totals') }}
having latest_year is null or latest_year < year(current_date) - {{ var('max_age_years') }}
