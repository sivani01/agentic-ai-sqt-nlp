import sqlglot
from sqlglot import exp

# Allowed top-level statements
ALLOWED_ROOTS = {"select", "with"}

# Disallowed AST node keys (stable across sqlglot versions)
DISALLOWED_KEYS = {
    "insert",
    "update",
    "delete",
    "drop",
    "truncate",
    "alter",
    "create",
    "grant",
    "revoke",
    "copy",
    "execute",
}


def validate_sql_text(sql_text: str):
    """
    Validate SQL string using sqlglot AST.
    Enforces:
    - SELECT / WITH only
    - No DML / DDL
    - Single-statement semantics
    """

    if not sql_text or not sql_text.strip():
        raise ValueError("Empty SQL is not allowed")

    # Normalize harmless trailing semicolon
    sql_text = sql_text.strip().rstrip(";")

    # Parse SQL
    try:
        parsed = sqlglot.parse_one(sql_text)
    except Exception as e:
        raise ValueError(f"SQL parse error: {e}")

    # Root statement check
    root = parsed.key.lower()
    if root not in ALLOWED_ROOTS:
        raise ValueError(
            f"Only SELECT or WITH statements are allowed. Found: {root.upper()}"
        )

    # Walk AST and block DDL/DML
    for node in parsed.walk():
        key = node.key.lower()
        if key in DISALLOWED_KEYS:
            raise ValueError(f"Disallowed SQL operation detected: {key.upper()}")

    return parsed


def _normalize_table_name(table_node: exp.Table) -> str:
    db_name = table_node.args.get("db")
    table_name = table_node.name
    if db_name:
        return f"{db_name}.{table_name}"
    return table_name


def enforce_schema_whitelist(parsed_sql: exp.Expression, schema: dict):
    """
    Enforce strict table/column whitelist from introspected schema.
    """
    allowed_tables = set(schema.keys())
    allowed_columns = {}
    for table_name, cols in schema.items():
        allowed_columns[table_name] = {c["name"] for c in cols if "name" in c}

    tables_in_query = [_normalize_table_name(t) for t in parsed_sql.find_all(exp.Table)]
    for table in tables_in_query:
        if table not in allowed_tables:
            raise ValueError(f"Table not allowed by schema whitelist: {table}")

    for col in parsed_sql.find_all(exp.Column):
        col_name = col.name
        if not col_name:
            continue
        if col_name == "*":
            continue
        if col.table:
            table_ref = col.table
            matched_table = None
            for table_name in allowed_tables:
                if table_name == table_ref or table_name.endswith(f".{table_ref}"):
                    matched_table = table_name
                    break
            if not matched_table:
                raise ValueError(f"Column references unknown table alias/name: {table_ref}.{col_name}")
            if col_name not in allowed_columns.get(matched_table, set()):
                raise ValueError(f"Column not allowed by schema whitelist: {matched_table}.{col_name}")
        else:
            # Unqualified column must exist in at least one referenced table
            found = False
            for table_name in tables_in_query:
                if col_name in allowed_columns.get(table_name, set()):
                    found = True
                    break
            if not found:
                raise ValueError(f"Unqualified column not found in referenced tables: {col_name}")
