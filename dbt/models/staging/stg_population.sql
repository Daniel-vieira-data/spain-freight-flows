select
    geo as province_code,
    TIME_PERIOD as year,
    OBS_VALUE::bigint as population,
    filename as source_file
from {{ read_bronze('population') }}
