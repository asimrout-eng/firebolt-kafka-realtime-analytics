#!/usr/bin/env bash
set -euo pipefail

FIREBOLT_CORE_URL_BASE=${FIREBOLT_CORE_URL:-http://localhost:3473}
DB=${FIREBOLT_DB:-demo_db}

run_sql() {
  local sql="$1"
  echo "Executing: $sql"
  curl -sS "${FIREBOLT_CORE_URL_BASE}?database=${DB}" --data-binary "$sql"
  echo ""
}

echo "Creating database $DB..."
curl -sS "${FIREBOLT_CORE_URL_BASE}" --data-binary "CREATE DATABASE IF NOT EXISTS \"$DB\";"

echo "Creating enhanced demo_events table..."
# Drop and recreate with rich structure
run_sql "DROP TABLE IF EXISTS demo_events;"

run_sql "CREATE TABLE demo_events (
  event_id INT,
  user_id INT,
  event_type TEXT,
  event_timestamp TIMESTAMP,
  country TEXT,
  city TEXT,
  product_id INT,
  product_name TEXT,
  category TEXT,
  revenue NUMERIC(10,2),
  device_type TEXT,
  browser TEXT,
  session_id TEXT,
  page_url TEXT,
  referrer TEXT
) PRIMARY INDEX event_id;"

echo "Database and enhanced table created!"
