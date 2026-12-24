# 0002: DuckDB and dbt instead of a cluster

**Context.** The whole history is under 50,000 rows. The project has to run on a laptop and in GitHub Actions at no cost.

**Decision.** DuckDB stores and computes. dbt organises the SQL in layers and runs the tests.

**Consequences.**
- A full build with its tests takes a few seconds.
- A cluster would add cost and start-up time without making anything faster at this size.
- Moving to another engine means changing the dbt profile, the `read_bronze` macro and a few functions, not the design.
