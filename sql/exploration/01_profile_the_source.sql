-- Questions asked before modelling. Run after the pipeline: duckdb -readonly data/freight.duckdb

-- 1. What is one row? No result means one row per province, year, direction and goods group.
select province_code, year, direction, goods_code, count(*) as copies
from silver.freight_by_goods
group by all
having count(*) > 1;

-- 2. How much is withheld, and in which goods?
select goods_code, count(*) as figures, count(*) filter (where is_withheld) as withheld
from silver.freight_by_goods
group by goods_code
order by withheld desc;

-- 3. Do the groups add up to the published total? They stay about 0.2% below.
select year, sum(unpublished_loaded_kt) / sum(loaded_kt) as unexplained_share
from gold.fct_province_year
group by year
order by year;

-- 4. Do loaded and unloaded match? They come from two datasets and differ only by rounding.
select
    year,
    sum(thousand_tonnes) filter (where direction = 'loaded') as loaded,
    sum(thousand_tonnes) filter (where direction = 'unloaded') as unloaded
from silver.freight_totals
group by year
order by year;
