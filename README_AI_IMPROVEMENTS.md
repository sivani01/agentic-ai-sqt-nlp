# AI Improvements Runbook

This document tracks implemented AI safety/quality upgrades for the PoC and how to test them.

## Implemented in this phase
1. SQL guardrails (strict)
- SELECT/WITH-only enforcement via SQL AST parsing.
- Disallowed DDL/DML operations blocked.
- Schema whitelist enforcement:
  - Table names must exist in introspected DB schema.
  - Referenced columns must exist in allowed tables.

2. Query/response logging + feedback labels
- New table: `ai_query_logs`.
- Captured fields include:
  - user query
  - generated SQL
  - params
  - intent
  - status (`success`, `validation_failed`, `execution_failed`, `generation_failed`, `verification_failed`)
  - row count
  - error message
  - feedback label (`good` / `bad`)
- Streamlit UI now allows one-click feedback tagging per query result.

## Files changed
- `migrations/0009_add_ai_query_logs.sql`
- `src/agent/sql_validator.py`
- `src/agent/validator_agent.py`
- `src/agent/universal.py`
- `src/mcp/observability.py`
- `app.py`

## How to apply
```bash
docker compose up -d --build
```

## Test checklist
1. Migration applied
```bash
docker compose exec -T db psql -U "$DB_USER" -d "$DB_NAME" -c "SELECT filename FROM schema_migrations WHERE filename='0009_add_ai_query_logs.sql';"
```

2. Happy-path query logs success
- Run query in app: `address of Pravin`
- Verify log row:
```bash
docker compose exec -T db psql -U "$DB_USER" -d "$DB_NAME" -c "SELECT status, row_count, feedback_label FROM ai_query_logs ORDER BY created_at DESC LIMIT 5;"
```

3. Validation failure is logged
- Ask a query likely to produce invalid column/table reference.
- Verify `status='validation_failed'` appears.

4. Feedback label persists
- Click `Mark Good` or `Mark Bad` in app.
- Verify in DB:
```bash
docker compose exec -T db psql -U "$DB_USER" -d "$DB_NAME" -c "SELECT id, feedback_label, updated_at FROM ai_query_logs WHERE feedback_label IS NOT NULL ORDER BY updated_at DESC LIMIT 10;"
```

## Notes
- This phase does not yet include auto-retry fallback, semantic caching, or eval suite.
- Next phase should add retry-on-failure and fixed benchmark prompts.

## Fixed Eval Suite (20 NL prompts)
A fixed eval set is now available to measure iteration quality.

### Files
- `evals/nl_eval_cases.json`
- `scripts/run_eval.py`

### Run eval
From project root:
```bash
python3 scripts/run_eval.py
```

If your app stack is Dockerized and DB is in containers, run after stack is up:
```bash
docker compose up -d
python3 scripts/run_eval.py
```

### Behavior
- Prints PASS/FAIL per case.
- Prints final accuracy (`passed/total`).
- Exits with code `1` if any case fails (CI-friendly).
