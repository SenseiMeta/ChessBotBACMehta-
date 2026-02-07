#!/usr/bin/env bash
# Quick sanity check: verify games.csv exists, run inspection, optionally run tiny pipeline sample.
set -e
cd "$(dirname "$0")/.."
echo "=== Chess Bot quickstart ==="

if [[ ! -f data/raw/games.csv ]] && [[ ! -f ~/Downloads/games.csv ]]; then
  echo "ERROR: games.csv not found. Copy it: cp ~/Downloads/games.csv data/raw/"
  exit 1
fi

echo "Running inspection..."
python3 -m src.data.inspect_csv
echo "Done. See reports/dataset_summary.md"
