#!/usr/bin/env bash
# Full pipeline: inspect -> ingest -> build examples -> train -> offline eval -> play eval.
# Ensure games.csv is in data/raw/ first.
set -e
cd "$(dirname "$0")/.."
echo "=== Chess Bot full pipeline ==="

if [[ ! -f data/raw/games.csv ]]; then
  echo "ERROR: data/raw/games.csv not found. Copy: cp ~/Downloads/games.csv data/raw/"
  exit 1
fi

python3 -m src.data.inspect_csv
python3 -m src.data.ingest
python3 -m src.data.build_examples
python3 -m src.data.splits
python3 -m src.data.report_dataset
python3 -m src.models.train
python3 -m src.models.eval_offline
python3 -m src.models.eval_play
echo "Pipeline complete. See reports/results.md"
