# src/agent/executor_agent.py

from src.mcp.universal_exec import execute_sql_safe


class SQLExecutionError(Exception):
    pass


def execute_sql(sql: str, params: dict, max_rows: int = 200):
    """
    Executor Agent

    Responsibilities:
    - Execute validated SQL safely
    - Enforce row limits
    - Return rows + metadata
    """

    if not sql:
        raise SQLExecutionError("Empty SQL provided for execution")

    try:
        rows = execute_sql_safe(sql, params, max_rows=max_rows)
    except Exception as e:
        raise SQLExecutionError(str(e))

    return {
        "rows": rows,
        "row_count": len(rows),
        "max_rows": max_rows,
    }
