# 0004: What counts as warehouse goods

**Context.** Quarry products and cement are among the heaviest flows, but they usually go from site to site. Counting them would make a province with quarries look like a logistics hub.

**Decision.** Classify each goods group in `dim_goods`. Warehouse goods are food and drink, mail and parcels, and grouped goods (mixed loads).

**Consequences.**
- This is our own classification, not an official one. It lives in one place, and the page reads the list from there.
- Some goods that do pass through warehouses are left out. Textiles and furniture are withheld for many provinces, so adding them would make provinces hard to compare.
