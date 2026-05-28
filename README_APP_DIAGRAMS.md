# App Visual Diagrams

This document gives a visual understanding of how the app works end-to-end.

## 1) System Architecture (Runtime)
```mermaid
flowchart LR
    U["User Browser<br/>Streamlit UI"] --> A["App Container<br/>Python + Streamlit"]
    A -->|NL Query| AG["AI Agent Pipeline<br/>src/agent/universal.py"]
    AG -->|Generate SQL| LLM["Gemini API<br/>gemini-2.5-flash"]
    AG -->|Validate SQL| VAL["SQL Guardrails<br/>sql_validator.py"]
    AG -->|Execute Safe SELECT| DB[(Postgres Container)]
    AG -->|Write Logs/Feedback| LOG[(ai_query_logs)]
    DB -->|Rows| AG
    AG -->|Answer + SQL + Rows| U

    subgraph Docker Compose
      A
      DB
    end
```

How to read:
- Browser sends natural-language question.
- App container runs AI pipeline.
- Pipeline calls Gemini for SQL/answer generation, validates SQL, queries DB, logs telemetry.
- Final answer + SQL + result rows are shown in Streamlit.

## 2) File & Module Dependency Map
```mermaid
flowchart TD
    APP["app.py<br/>Streamlit UI"] --> UNI[src/agent/universal.py]
    APP --> OBS[src/mcp/observability.py]

    UNI --> GEN[src/agent/generator_agent.py]
    UNI --> VALAG[src/agent/validator_agent.py]
    UNI --> EXEC[src/agent/executor_agent.py]
    UNI --> EXP[src/agent/explainer_agent.py]
    UNI --> SCH[src/agent/schema.py]
    UNI --> ENT[src/agent/entity_extractor.py]
    UNI --> OBS

    VALAG --> SQLV[src/agent/sql_validator.py]
    EXEC --> UEXEC[src/mcp/universal_exec.py]

    OBS --> DBMOD[src/mcp/db.py]
    UEXEC --> DB[(Postgres)]
    DBMOD --> DB

    ENTRY[scripts/entrypoint.sh] --> MIG[scripts/run_migrations.py]
    MIG --> DB

    LOAD[scripts/load_data.py] --> DB
    EVAL[scripts/run_eval.py] --> UNI
```

How to read:
- `app.py` is the UI entry.
- `universal.py` orchestrates all AI steps.
- Validator/executor/observability modules connect to DB safely.
- Startup and migration/ingestion scripts support operations at runtime.

## 3) AI Query Lifecycle (Step-by-Step)
```mermaid
sequenceDiagram
    participant User
    participant UI as Streamlit UI
    participant Orchestrator as universal.py
    participant LLM as Gemini
    participant Validator as sql_validator.py
    participant DB as Postgres
    participant Logs as ai_query_logs

    User->>UI: Enter natural-language query
    UI->>Orchestrator: generate_and_run(query)

    Orchestrator->>Orchestrator: Load schema + entities
    Orchestrator->>LLM: Generate SQL + params + intent
    LLM-->>Orchestrator: SQL payload

    Orchestrator->>Validator: Validate AST + whitelist
    Validator-->>Orchestrator: safe / error

    alt Validation success
        Orchestrator->>DB: Execute SELECT with params
        DB-->>Orchestrator: rows
        Orchestrator->>LLM: Generate user-facing answer
        LLM-->>Orchestrator: final answer
        Orchestrator->>Logs: status=success
        Orchestrator-->>UI: answer + sql + params + rows
    else Validation/Execution/Generation failure
        Orchestrator->>Logs: status=failure + error details
        Orchestrator-->>UI: error + debug logs
    end
```

How AI acts in-between:
- First LLM call: converts question -> SQL intent.
- Deterministic safety layer: blocks unsafe/non-whitelisted SQL.
- DB executes only validated query.
- Second LLM call: converts raw rows -> user-readable answer.
- Observability logs every run for evaluation and feedback.

## Notes
- Legacy `address` table is still supported (backward compatibility).
- New normalized tables (`clients`, `client_addresses`) are added for scaling.
- Migration tracking table (`schema_migrations`) ensures idempotent startup.
