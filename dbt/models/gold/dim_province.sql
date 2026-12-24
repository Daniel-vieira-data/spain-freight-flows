select province_code, province, region
from {{ ref('provinces') }}
