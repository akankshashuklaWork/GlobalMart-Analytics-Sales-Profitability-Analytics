#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "$0")" && pwd)"
cd "$ROOT"

PYTHON="${PYTHON:-python3}"
if [[ -x ".venv/bin/python" ]]; then
  PYTHON=".venv/bin/python"
fi

echo "==> Step 1/2: Clean raw data"
"$PYTHON" scripts/01_clean_data.py

echo "==> Step 2/2: Build SQLite database"
"$PYTHON" scripts/02_build_sql_db.py

echo ""
echo "Done. Launch the dashboard with: bash run_streamlit.sh"
