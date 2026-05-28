#!/usr/bin/env python3
"""
Bulk upsert loader for normalized production tables.

Expected CSV headers:
- client_name (required)
- address_line (required)
- zipcode (required)
- city (optional)
- state (optional)
- country (optional)
- is_primary (optional: true/false)
- source (optional)

Usage:
  python scripts/load_data.py --file data/clients.csv
"""

import argparse
import csv
import os
from pathlib import Path

import psycopg2
from dotenv import load_dotenv

load_dotenv()


def get_conn():
    return psycopg2.connect(
        dbname=os.getenv("DB_NAME"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        host=os.getenv("DB_HOST"),
        port=os.getenv("DB_PORT"),
        connect_timeout=5,
    )


def to_bool(value: str, default: bool = True) -> bool:
    if value is None or value == "":
        return default
    return str(value).strip().lower() in {"1", "true", "yes", "y"}


def upsert_row(cur, row: dict):
    client_name = (row.get("client_name") or "").strip()
    address_line = (row.get("address_line") or "").strip()
    zipcode = (row.get("zipcode") or "").strip()

    if not client_name or not address_line or not zipcode:
        raise ValueError("client_name, address_line, zipcode are required")

    city = (row.get("city") or "").strip() or None
    state = (row.get("state") or "").strip() or None
    country = (row.get("country") or "").strip() or "India"
    source = (row.get("source") or "csv_bulk_load").strip() or "csv_bulk_load"
    is_primary = to_bool(row.get("is_primary"), default=True)

    cur.execute(
        """
        INSERT INTO clients (client_name)
        VALUES (%s)
        ON CONFLICT (LOWER(client_name)) DO NOTHING;
        """,
        (client_name,),
    )

    cur.execute(
        "SELECT id FROM clients WHERE LOWER(client_name) = LOWER(%s)",
        (client_name,),
    )
    client_id = cur.fetchone()[0]

    cur.execute(
        """
        INSERT INTO client_addresses (
            client_id, address_line, city, state, country, zipcode, is_primary, source
        )
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
        ON CONFLICT (client_id, address_line, zipcode)
        DO UPDATE SET
            city = EXCLUDED.city,
            state = EXCLUDED.state,
            country = EXCLUDED.country,
            is_primary = EXCLUDED.is_primary,
            source = EXCLUDED.source;
        """,
        (client_id, address_line, city, state, country, zipcode, is_primary, source),
    )

    # Backward compatibility: keep legacy table available for existing app flow.
    cur.execute(
        """
        INSERT INTO address (client_name, address_line, zipcode)
        VALUES (%s, %s, %s)
        ON CONFLICT DO NOTHING;
        """,
        (client_name, address_line, zipcode),
    )


def main():
    parser = argparse.ArgumentParser(description="Bulk load data into normalized client/address model")
    parser.add_argument("--file", required=True, help="CSV file path")
    args = parser.parse_args()

    file_path = Path(args.file)
    if not file_path.exists():
        raise SystemExit(f"CSV file not found: {file_path}")

    inserted = 0
    failed = 0

    conn = get_conn()
    try:
        with conn.cursor() as cur:
            with file_path.open("r", encoding="utf-8", newline="") as f:
                reader = csv.DictReader(f)
                for row_num, row in enumerate(reader, start=2):
                    try:
                        upsert_row(cur, row)
                        inserted += 1
                    except Exception as e:
                        failed += 1
                        print(f"[WARN] Row {row_num} skipped: {e}")
            conn.commit()
    finally:
        conn.close()

    print(f"Done. processed={inserted + failed}, upserted={inserted}, failed={failed}")


if __name__ == "__main__":
    main()
