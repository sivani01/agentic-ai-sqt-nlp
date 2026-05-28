import json
from typing import Any, Dict, Optional

from src.mcp.db import execute_query


def _to_json(value: Any) -> str:
    return json.dumps(value if value is not None else {})


def log_query_event(
    user_query: str,
    status: str,
    generated_sql: Optional[str] = None,
    params: Optional[Dict[str, Any]] = None,
    intent: Optional[str] = None,
    error_message: Optional[str] = None,
    row_count: Optional[int] = None,
) -> Optional[str]:
    """Persist one AI query attempt and return log id."""
    query = """
        INSERT INTO ai_query_logs (
            user_query, generated_sql, params, intent, status, error_message, row_count
        )
        VALUES (%s, %s, %s::jsonb, %s, %s, %s, %s)
        RETURNING id;
    """
    rows = execute_query(
        query,
        (
            user_query,
            generated_sql,
            _to_json(params),
            intent,
            status,
            error_message,
            row_count,
        ),
    )
    if not rows:
        return None
    return str(rows[0]["id"])


def update_feedback(log_id: str, feedback_label: str, feedback_note: Optional[str] = None) -> bool:
    """Update feedback label for a logged query attempt."""
    query = """
        UPDATE ai_query_logs
        SET feedback_label = %s,
            feedback_note = %s
        WHERE id = %s
        RETURNING id;
    """
    rows = execute_query(query, (feedback_label, feedback_note, log_id))
    return bool(rows)
