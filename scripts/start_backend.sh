#!/usr/bin/env bash
# Start the ML backend API (required for ML bot mode in the frontend)
set -e
cd "$(dirname "$0")/.."
python3 -m uvicorn src.web.app:app --host 127.0.0.1 --port 8000
