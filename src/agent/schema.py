# src/agent/schema.py
import os
import json
from pathlib import Path
from dotenv import load_dotenv
import psycopg2

load_dotenv()

CACHE = Path(".cache") / "schema.json"

def get_db_conn():
    return psycopg2.connect(
        dbname=os.getenv("DB_NAME"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        host=os.getenv("DB_HOST"),
        port=os.getenv("DB_PORT"),
        connect_timeout=5
    )

def introspect_schema(refresh: bool = False):
    """
    Returns a dict: {table_name: [ {name: col, type: type}, ... ], ...}
    Caches result to .cache/schema.json
    """
    # ensure cache dir exists
    CACHE.parent.mkdir(parents=True, exist_ok=True)

    if CACHE.exists() and not refresh:
        try:
            return json.loads(CACHE.read_text())
        except Exception:
            pass

    conn = get_db_conn()
    cur = conn.cursor()
    cur.execute("""
        SELECT table_schema, table_name, column_name, data_type
        FROM information_schema.columns
        WHERE table_schema NOT IN ('pg_catalog','information_schema')
        ORDER BY table_schema, table_name, ordinal_position;
    """)
    rows = cur.fetchall()
    schema = {}
    for schema_name, table_name, column_name, data_type in rows:
        key = f"{schema_name}.{table_name}" if schema_name != 'public' else table_name
        schema.setdefault(key, []).append({"name": column_name, "type": data_type})
    cur.close()
    conn.close()
    CACHE.write_text(json.dumps(schema))
    return schema
