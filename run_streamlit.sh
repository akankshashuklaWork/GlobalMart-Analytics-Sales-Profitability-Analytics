#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "$0")" && pwd)"
cd "$ROOT"

PYTHON="${PYTHON:-python3}"
if [[ -x ".venv/bin/python" ]]; then
  PYTHON=".venv/bin/python"
fi

if [[ ! -f "data/superstore_clean.csv" ]]; then
  echo "Data not found. Running pipeline first..."
  bash run_pipeline.sh
fi

exec "$PYTHON" -m streamlit run app.py
