# src/mcp/universal_exec.py
import os, time, logging
from dotenv import load_dotenv
import psycopg2
from psycopg2.extras import RealDictCursor
load_dotenv()

logger = logging.getLogger(__name__)

def get_conn():
    return psycopg2.connect(
        dbname=os.getenv("DB_NAME"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        host=os.getenv("DB_HOST"),
        port=os.getenv("DB_PORT"),
        connect_timeout=5
    )

def execute_sql_safe(sql: str, params: dict = None, max_rows: int = 200):
    conn = get_conn()
    cur = conn.cursor(cursor_factory=RealDictCursor)
    try:
        cur.execute(sql, params or {})
        rows = cur.fetchmany(max_rows)
        # rollback to be extra safe with any accidental side-effects
        conn.rollback()
        cur.close()
        conn.close()
        return rows
    except Exception:
        conn.rollback()
        cur.close()
        conn.close()
        raise
