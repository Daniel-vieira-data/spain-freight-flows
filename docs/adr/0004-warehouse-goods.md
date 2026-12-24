# 0004: What counts as warehouse goods

**Context.** Quarry products and cement are among the heaviest flows, but they usually go from site to site. Counting them would make a province with quarries look like a logistics hub.

**Decision.** Classify each goods group in `dim_goods`. Warehouse goods are food and drink, machinery and electronics, mail and parcels, and grouped goods (mixed loads).

**Consequences.**
- This is our own classification, not an official one. It lives in one place, and the page reads the list from there.
- Some goods that do pass through warehouses are left out. In the six years compared, Eurostat withholds 64% of the province figures for textiles and 39% for furniture and other manufactures, against 13% for machinery and electronics. Adding the first two would move national growth from 49% to 51%, but would raise the provinces with a withheld figure from 39 to 51 of 59.
