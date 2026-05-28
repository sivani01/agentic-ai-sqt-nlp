import os
import psycopg2
from psycopg2.extras import RealDictCursor
from dotenv import load_dotenv

load_dotenv()

def get_connection():
    """
    Returns a PostgresSQL connection using env variables.
    using RealDictCursor makes rows return as Python dicts.
    """
    conn = psycopg2.connect(
            dbname=os.getenv("DB_NAME"),
            user=os.getenv("DB_USER"),
            password=os.getenv("DB_PASSWORD"),
            host=os.getenv("DB_HOST"),
            port=os.getenv("DB_PORT"),
            cursor_factory=RealDictCursor
    )
    return conn

def fetch_all(query, params=None):
    """
    Executes a SQL SELECT Query and returns all rows as list[dict].
    """
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(query, params)
    rows = cur.fetchall()
    cur.close()
    conn.close()
    return rows

def execute_query(query, params=None):
    """
    Executes INSERT/UPDATE/DELETE or select safely.
    Returns rows (if SELECT) or None
    """
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(query, params)
    try:
        rows = cur.fetchall() # SELECT return rows
    except psycopg2.ProgrammingError:
        rows = None   # NON-SELECT queries
    conn.commit()
    cur.close()
    conn.close()
    return rows
