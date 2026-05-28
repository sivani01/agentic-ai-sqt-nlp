# AI Database Query Agent (Streamlit + Postgres)

This project is now set up for pull-and-run using Docker Compose.

## Documentation
- Main app setup: this file
- Database maintenance guide: `README_DB_MAINTENANCE.md`
- AI improvements + test runbook: `README_AI_IMPROVEMENTS.md`
- Scaling and production roadmap: `README_SCALING_ROADMAP.md`
- Visual architecture and flow diagrams: `README_APP_DIAGRAMS.md`
- Clean active file map: `README_CLEAN_ARCH.md`

## Prerequisites
- Docker Desktop (or Docker Engine + Compose plugin)

## Quick Start
1. Copy env template:
   ```bash
   cp .env.example .env
   ```
2. Set your Gemini API key in `.env`:
   ```env
   GEMINI_API_KEY=your_real_key
   ```
3. Build and run:
   ```bash
   docker compose up --build
   ```
4. Open the app:
   - http://localhost:8501

## What Starts Automatically
- `db`: PostgreSQL 16 container
- `app`: Streamlit app container
- App waits for DB health, then runs all SQL migrations in `migrations/*.sql` before starting Streamlit.

## Useful Commands
- Stop stack:
  ```bash
  docker compose down
  ```
- Stop and remove DB volume (full reset):
  ```bash
  docker compose down -v
  ```
- Rebuild after dependency/code changes:
  ```bash
  docker compose up --build
  ```

## Troubleshooting
- `GEMINI_API_KEY` missing or invalid:
  - SQL generation will fail; update `.env` and restart containers.
- DB connection issues:
  - Check container health with:
    ```bash
    docker compose ps
    ```
  - Ensure port `5432` is available locally, or change `DB_PORT` in `.env`.
- Migration errors:
  - View logs:
    ```bash
    docker compose logs app
    ```

## Notes
- Postgres data persists in the `postgres_data` Docker volume across restarts.
- Schema cache persists in local `./.cache` mounted into the app container.
- Migrations are tracked in a `schema_migrations` table, so each `migrations/*.sql` file is applied only once per database.
- App image is optimized to run migrations via Python (no `postgresql-client` package needed in container).

## Adding Future DB Changes
1. Create a new file in `migrations/` with the next sequence number, for example:
   - `0008_add_orders_table.sql`
2. Add your schema/data SQL changes inside that file.
3. Restart the app:
   ```bash
   docker compose up --build
   ```
4. The new migration will be applied once and recorded in `schema_migrations`.
