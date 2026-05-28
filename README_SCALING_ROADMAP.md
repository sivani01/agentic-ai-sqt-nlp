# Scaling & Production Readiness Roadmap

This document describes the non-breaking path from PoC schema to scalable production data operations.

## What is implemented now
1. Normalized data model (backward-compatible)
- `clients`
- `client_addresses`
- legacy `address` table retained for existing app compatibility

2. Safe backfill migration
- Migration: `migrations/0010_add_normalized_client_address_model.sql`
- Existing `address` data is copied into normalized tables.

3. Bulk upsert ingestion utility
- Script: `scripts/load_data.py`
- CSV-based upsert into normalized tables.
- Also writes into legacy `address` table to avoid breaking current query paths.

## Apply migration
```bash
docker compose up -d --build
```

Validate:
```bash
docker compose exec -T db psql -U "$DB_USER" -d "$DB_NAME" -c "SELECT filename FROM schema_migrations WHERE filename='0010_add_normalized_client_address_model.sql';"
```

## Verify normalized data
```bash
docker compose exec -T db psql -U "$DB_USER" -d "$DB_NAME" -c "SELECT COUNT(*) FROM clients;"
docker compose exec -T db psql -U "$DB_USER" -d "$DB_NAME" -c "SELECT COUNT(*) FROM client_addresses;"
```

## Bulk load new data
Prepare CSV with headers:
- `client_name,address_line,zipcode,city,state,country,is_primary,source`

Run:
```bash
docker compose exec -T app python scripts/load_data.py --file /app/data/clients.csv
```

Note:
- `client_name`, `address_line`, `zipcode` are required.
- Upserts are idempotent for normalized tables.

## Non-breaking rollout strategy
1. Keep current app reading legacy `address` for now.
2. Write all new data through `scripts/load_data.py` (fills both normalized + legacy).
3. Add new AI query paths over normalized tables gradually.
4. Switch fully only after eval + regression pass.

## Next recommended upgrades
1. Add API ingestion mode (beyond CSV).
2. Add `semantic_catalog` table for domain metadata/synonyms.
3. Add retry-on-failure SQL generation loop.
4. Add semantic cache for validated SQL reuse.
5. Add release gate using `scripts/run_eval.py` pass threshold.
