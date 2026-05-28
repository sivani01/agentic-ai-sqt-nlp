#!/usr/bin/env sh
set -e

if [ -z "$DB_HOST" ] || [ -z "$DB_PORT" ] || [ -z "$DB_USER" ] || [ -z "$DB_NAME" ]; then
  echo "Missing required DB env vars. Please set DB_HOST, DB_PORT, DB_USER, DB_NAME."
  exit 1
fi

echo "Waiting for Postgres and applying migrations..."
python /app/scripts/run_migrations.py

echo "Starting Streamlit..."
exec streamlit run app.py --server.address=0.0.0.0 --server.port=8501
