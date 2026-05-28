# Database Maintenance Guide

This guide covers how to maintain schema and data safely in this project.

## How Migrations Work
- Migration files live in `migrations/` and run in filename order.
- Startup script tracks applied files in `schema_migrations` table.
- Each migration file is applied only once per database.

## Add a New Schema/Data Change
1. Create the next migration file:
   - Example: `migrations/0008_add_orders_table.sql`
2. Add your SQL change (`CREATE/ALTER/INSERT/UPDATE`).
3. Keep migration idempotent when possible:
   - `CREATE TABLE IF NOT EXISTS ...`
   - `ALTER TABLE ... ADD COLUMN IF NOT EXISTS ...`
   - `INSERT ... ON CONFLICT ...`
4. Apply changes:
   ```bash
   docker compose up --build
   ```
5. Confirm migration was recorded:
   ```bash
   docker compose exec db psql -U "$DB_USER" -d "$DB_NAME" -c "SELECT * FROM schema_migrations ORDER BY applied_at DESC;"
   ```

## Add Seed Data Safely
- Prefer adding seed changes via a new migration file (recommended).
- Avoid raw duplicate inserts; use one of:
  - `ON CONFLICT` (if unique key exists)
  - `WHERE NOT EXISTS` pattern

## Verify Current DB State
- Open DB shell:
  ```bash
  docker compose exec db psql -U "$DB_USER" -d "$DB_NAME"
  ```
- List tables:
  ```sql
  \dt
  ```
- Inspect query templates:
  ```sql
  SELECT name, description FROM query_templates ORDER BY name;
  ```
- Inspect addresses:
  ```sql
  SELECT client_name, zipcode FROM address ORDER BY client_name;
  ```

## Backup and Restore
- Backup:
  ```bash
  docker compose exec db pg_dump -U "$DB_USER" -d "$DB_NAME" > backup_$(date +%Y%m%d_%H%M%S).sql
  ```
- Restore into running DB:
  ```bash
  cat backup.sql | docker compose exec -T db psql -U "$DB_USER" -d "$DB_NAME"
  ```

## Reset Database (Dangerous)
Use only when you want a clean environment.

```bash
docker compose down -v
docker compose up --build
```

This deletes Docker volume data and rebuilds DB from migrations.

## Troubleshooting
- Migration failed on startup:
  - Check logs:
    ```bash
    docker compose logs app
    ```
  - Fix the failing migration and restart:
    ```bash
    docker compose up --build
    ```
- DB seems out of sync with code:
  - Check applied migrations in `schema_migrations`.
  - Add a new migration for corrective changes instead of editing old applied files.

## Team Best Practices
- Never edit old migration files that are already applied in shared environments.
- Always create a new migration for new changes.
- Keep migrations small and focused.
- Treat manual SQL in production-like DB as emergency-only; backfill in migrations afterwards.
