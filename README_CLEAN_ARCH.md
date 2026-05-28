# Clean Active Architecture

This file lists only the active runtime components after cleanup.

## Core Runtime Path
1. `app.py`
- Streamlit UI entrypoint.
- Takes user query and calls `generate_and_run()`.

2. `src/agent/universal.py`
- Main orchestrator.
- Flow: schema -> entities -> SQL generation -> validation -> execution -> explanation -> logging.

3. `src/agent/generator_agent.py`
- Calls Gemini to generate SQL + params + intent.

4. `src/agent/validator_agent.py` + `src/agent/sql_validator.py`
- Enforces SELECT-only and schema whitelist safety.

5. `src/agent/executor_agent.py` + `src/mcp/universal_exec.py`
- Executes validated SQL safely against Postgres.

6. `src/agent/explainer_agent.py`
- Generates final user-facing answer (LLM-first, rule fallback).

7. `src/mcp/observability.py`
- Writes query outcome and feedback to `ai_query_logs`.

## Data + Schema Helpers
- `src/agent/schema.py`: introspects DB schema and caches it.
- `src/agent/entity_extractor.py`: builds canonical entities from DB values.
- `src/mcp/db.py`: shared DB connection and query helpers.

## Operations Scripts
- `scripts/entrypoint.sh`: app container startup.
- `scripts/run_migrations.py`: migration runner with `schema_migrations` tracking.
- `scripts/load_data.py`: bulk CSV upsert into normalized tables.
- `scripts/run_eval.py`: fixed NL eval runner.

## Data & Configuration
- `migrations/*.sql`: schema/data history (idempotent, ordered).
- `evals/nl_eval_cases.json`: fixed query benchmark set.
- `docker-compose.yml`: app + db services.
- `Dockerfile`: app image build.
- `.env.example`: user-editable env template.

## Current Active Tables
- Legacy compatibility: `address`, `query_templates`
- Observability: `ai_query_logs`
- Scalable normalized model: `clients`, `client_addresses`

## What to Read First
1. `README.md`
2. `README_APP_DIAGRAMS.md`
3. `README_AI_IMPROVEMENTS.md`
4. `README_SCALING_ROADMAP.md`
