select province_code, year, population
from {{ ref('stg_population') }}
