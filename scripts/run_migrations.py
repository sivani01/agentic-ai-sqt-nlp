import glob
import os
import time
from pathlib import Path

import psycopg2


def get_conn():
    return psycopg2.connect(
        dbname=os.getenv("DB_NAME"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        host=os.getenv("DB_HOST"),
        port=os.getenv("DB_PORT"),
        connect_timeout=5,
    )


def wait_for_db(max_attempts: int = 60, sleep_s: int = 2) -> None:
    for attempt in range(1, max_attempts + 1):
        try:
            conn = get_conn()
            conn.close()
            print("Postgres is ready.")
            return
        except Exception as exc:
            print(f"Waiting for Postgres (attempt {attempt}/{max_attempts}): {exc}")
            time.sleep(sleep_s)
    raise RuntimeError("Database did not become ready in time")


def ensure_migration_table(conn) -> None:
    with conn.cursor() as cur:
        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS schema_migrations (
                filename TEXT PRIMARY KEY,
                applied_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
            );
            """
        )
    conn.commit()


def apply_migrations(conn, migrations_dir: str = "/app/migrations") -> None:
    files = sorted(glob.glob(str(Path(migrations_dir) / "*.sql")))
    if not files:
        print("No migration files found.")
        return

    for file_path in files:
        filename = os.path.basename(file_path)
        with conn.cursor() as cur:
            cur.execute(
                "SELECT 1 FROM schema_migrations WHERE filename = %s",
                (filename,),
            )
            already_applied = cur.fetchone() is not None

        if already_applied:
            print(f"Skipping already applied migration: {filename}")
            continue

        print(f"Applying migration: {filename}")
        sql = Path(file_path).read_text(encoding="utf-8")

        with conn.cursor() as cur:
            cur.execute(sql)
            cur.execute(
                """
                INSERT INTO schema_migrations (filename)
                VALUES (%s)
                ON CONFLICT (filename) DO NOTHING
                """,
                (filename,),
            )
        conn.commit()


if __name__ == "__main__":
    wait_for_db()
    conn = get_conn()
    try:
        ensure_migration_table(conn)
        apply_migrations(conn)
    finally:
        conn.close()
