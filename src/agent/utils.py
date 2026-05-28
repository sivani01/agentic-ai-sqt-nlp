# src/agent/utils.py
import re
import html

def sql_escape_literal(value: str) -> str:
    """
    Escape single quotes for SQL literal embedding,
    and return value surrounded by single quotes.
    """
    if value is None:
        return "NULL"
    if not isinstance(value, str):
        return str(value)
    # basic escape for single quote
    safe = value.replace("'", "''")
    return f"'{safe}'"

def apply_params_for_validation(sql: str, params: dict) -> str:
    """
    Replace psycopg2-style named params %(name)s with SQL-literals escaped.
    This is ONLY for validation (we will still execute original SQL with params).
    """
    if not params:
        return sql
    res = sql
    # Replace pattern %(name)s
    for k, v in params.items():
        placeholder = f"%({k})s"
        safe_val = sql_escape_literal(str(v))
        res = res.replace(placeholder, safe_val)
    # Also handle plain %s placeholders (positional) if any by not replacing
    return res
