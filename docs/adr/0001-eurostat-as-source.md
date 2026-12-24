# 0001: Eurostat as the only source

**Context.** The question needs freight by province over many years. The data must be public, free and usable without a key.

**Decision.** Use three Eurostat datasets: goods loaded (`road_go_na_rl3g`), goods unloaded (`road_go_na_ru3g`) and population (`demo_r_pjangrp3`).

**Consequences.**
- All three share the same province codes (NUTS 3), so no mapping between sources is needed.
- Loaded and unloaded are separate datasets that must agree, which gives a strong quality test.
- The data is annual and covers national trips by lorries registered in Spain. International trips, foreign lorries, rail and ports are not included.
