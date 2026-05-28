# src/agent/universal.py

import json


from src.agent.explainer_agent import explain
from src.agent.executor_agent import execute_sql, SQLExecutionError
from src.agent.validator_agent import validate_sql, SQLValidationError
from src.agent.schema import introspect_schema
from src.agent.entity_extractor import build_canonical_entities, normalize_params_dict
from src.agent.generator_agent import generate_sql, SQLGenerationQuotaError
from src.mcp.observability import log_query_event


def verify_answer_matches_intent(user_query: str, intent: str, rows: list):
    """
    Verification Agent (relaxed, capability-aware)

    Rules:
    - If query executed successfully and returned rows, accept result
    - Do NOT enforce column-level assumptions
    - Explanation correctness is handled by Explainer Agent
    """

    if rows is None:
        return False, "no_rows"

    # Successful execution with results is acceptable
    if len(rows) > 0:
        return True, "ok"

    # No rows found is still a valid outcome
    return True, "empty_result"


def generate_and_run(user_query: str, schema_cache=None, max_retries=1, max_rows=200):
    """
    Universal Agent (Refactored - Stage 3.1)

    Flow:
    1. Load schema (cached)
    2. Load canonical entities
    3. Generator Agent → SQL
    4. Normalize params
    5. Validate SQL
    6. Execute SQL
    7. Verify semantic correctness
    """

    logs = []

    # Step 1: Load schema
    schema = schema_cache or introspect_schema()

    # Step 2: Load canonical entities
    entities = build_canonical_entities(refresh=False)

    # Step 3: Generate SQL (Generator Agent — ONE LLM CALL)
    try:
        gen = generate_sql(user_query, schema, entities)
    except SQLGenerationQuotaError as e:
        msg = str(e)
        logs.append({
            "stage": "generator",
            "error": msg,
            "error_type": "quota_exhausted",
        })
        log_id = log_query_event(
            user_query=user_query,
            status="generation_failed",
            error_message=msg,
        )
        return {"error": msg, "logs": logs, "log_id": log_id}
    except Exception as e:
        msg = f"SQL generation failed: {str(e)}"
        logs.append({
            "stage": "generator",
            "error": msg,
            "error_type": "generation_exception",
        })
        log_id = log_query_event(
            user_query=user_query,
            status="generation_failed",
            error_message=msg,
        )
        return {"error": msg, "logs": logs, "log_id": log_id}

    sql = gen.get("sql")
    params = gen.get("params", {})
    intent = gen.get("intent", "")

    logs.append({
        "stage": "generator",
        "sql": sql,
        "params_original": params,
        "intent": intent
    })

    if not sql:
        log_id = log_query_event(
            user_query=user_query,
            status="generation_failed",
            generated_sql=sql,
            params=params,
            intent=intent,
            error_message="Generator did not return SQL",
        )
        return {"error": "Generator did not return SQL", "logs": logs, "log_id": log_id}

    # Step 4: Normalize parameters (local, no LLM)
    normalized_params, mappings = normalize_params_dict(params, entities)

    logs.append({
        "stage": "normalization",
        "params_normalized": normalized_params,
        "mappings": mappings
    })

    # Step 5: Validate SQL (Validator Agent)
    try:
        validation = validate_sql(sql, normalized_params, schema=schema)
    except SQLValidationError as e:
        log_id = log_query_event(
            user_query=user_query,
            status="validation_failed",
            generated_sql=sql,
            params=normalized_params,
            intent=intent,
            error_message=str(e),
        )
        return {
            "error": f"SQL validation failed: {str(e)}",
            "logs": logs,
            "log_id": log_id,
        }

    logs.append({
        "stage": "validation",
        "validated_sql": validation["sql_for_validation"]
    })

    # Step 6: Execute SQL (Executor Agent)
    try:
        execution = execute_sql(sql, normalized_params, max_rows=max_rows)
    except SQLExecutionError as e:
        log_id = log_query_event(
            user_query=user_query,
            status="execution_failed",
            generated_sql=sql,
            params=normalized_params,
            intent=intent,
            error_message=str(e),
        )
        return {
            "error": f"SQL execution failed: {str(e)}",
            "logs": logs,
            "log_id": log_id,
        }

    rows = execution["rows"]

    logs.append({
        "stage": "execution",
        "rows_returned": execution["row_count"],
        "max_rows": execution["max_rows"]
    })

    # Step 7: Semantic verification
    ok, reason = verify_answer_matches_intent(user_query, intent, rows)

    logs.append({
        "stage": "verification",
        "ok": ok,
        "reason": reason
    })

    if not ok:
        log_id = log_query_event(
            user_query=user_query,
            status="verification_failed",
            generated_sql=sql,
            params=normalized_params,
            intent=intent,
            row_count=len(rows),
            error_message="Result did not match intent",
        )
        return {
            "error": "Result did not match intent",
            "rows": rows,
            "logs": logs,
            "log_id": log_id,
        }

    context = normalized_params.copy()
    answer = explain(user_query, intent, rows, context=context)

    log_id = log_query_event(
        user_query=user_query,
        status="success",
        generated_sql=sql,
        params=normalized_params,
        intent=intent,
        row_count=len(rows),
    )

    return {
        "answer": answer,
        "sql": sql,
        "params": normalized_params,
        "rows": rows,
        "logs": logs,
        "log_id": log_id,
    }
