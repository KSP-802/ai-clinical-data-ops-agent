# dbt Skeleton

This is a lightweight dbt project skeleton. Configure your `profiles.yml` (e.g., SQLite, DuckDB, or Postgres)
and run:

```bash
dbt deps
dbt seed   # if you add seeds
dbt run
dbt test
```

Included models:
- `raw_dm.sql` (pass-through)
- `sdtm_dm.sql` (SDTM-style view)

> For a quick demo, you can adapt to DuckDB or SQLite (via community adapters).
