# src/agent/validator_agent.py

from src.agent.sql_validator import validate_sql_text, enforce_schema_whitelist
from src.agent.utils import apply_params_for_validation


class SQLValidationError(Exception):
    pass


def validate_sql(sql: str, params: dict, schema: dict = None):
    """
    Validator Agent

    Responsibilities:
    - Inline params for validation
    - Validate SQL syntax & safety
    - Ensure SELECT-only
    """

    if not sql:
        raise SQLValidationError("Empty SQL provided")

    # Inline params for parser validation
    sql_for_validation = apply_params_for_validation(sql, params)

    # Validate using sqlglot (raises on failure)
    try:
        parsed_sql = validate_sql_text(sql_for_validation)
        if schema:
            enforce_schema_whitelist(parsed_sql, schema)
    except ValueError as e:
        raise SQLValidationError(str(e))

    return {
        "sql": sql,
        "params": params,
        "sql_for_validation": sql_for_validation,
    }
