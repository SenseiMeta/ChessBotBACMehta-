# Chess Bot — dataset-driven policy + playable CLI

A reproducible chess bot that uses the **Kaggle chess games dataset** (`games.csv`) for training a next-move policy and provides a CLI (and optional UCI) to play against the bot.

## Dataset

- **Source:** Kaggle chess games (e.g. [Lichess / Chess Games](https://www.kaggle.com/datasets/datasnaek/chess)).
- **File:** `games.csv` — one row per game with columns: `id`, `rated`, `created_at`, `last_move_at`, `turns`, `victory_status`, `winner`, `increment_code`, `white_id`, `white_rating`, `black_id`, `black_rating`, `moves`, `opening_eco`, `opening_name`, `opening_ply`.
- **Chess content:** Space-separated **SAN** move list in `moves`; no PGN/FEN columns. Result in `winner` (white/black/draw); ratings and openings available.

See **reports/dataset_summary.md** for the full dataset reality report (schema, supported tasks, risks).

## Placing the dataset

If you downloaded `games.csv` to `~/Downloads`:

```bash
# From repo root (chess-bot/)
cp ~/Downloads/games.csv data/raw/
```

The pipeline uses `data/raw/games.csv`. The inspection script also checks `~/Downloads/games.csv` if the file is not in `data/raw/`.

## One-command setup and run

```bash
cd chess-bot
python3 -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

**Phase 1 — Inspect dataset (run first):**

```bash
python3 -m src.data.inspect_csv
```

Then see `reports/dataset_summary.md`. Full pipeline scripts:

- **Quick sanity check:** `bash scripts/quickstart.sh`
- **Full pipeline:** `bash scripts/run_all.sh`

## How to play the bot

### Web UI (recommended)

1. **Start the ML backend** (required for ML bot mode):
   ```bash
   bash scripts/start_backend.sh
   # or: python3 -m uvicorn src.web.app:app --host 127.0.0.1 --port 8000
   ```

2. **Start the frontend:**
   ```bash
   cd frontend && npm install && npm run dev
   ```

3. Open http://localhost:3000 — **ML** mode is the default and uses the trained policy. Random and Heuristic modes run fully in the browser.

### CLI

- **CLI:** `python3 -m src.play.cli_play --mode baseline` or `--mode ml` (after training).
- **Evaluation:** Offline eval on test set → `reports/results.md`. Play eval (bot vs baseline) via `src.models.eval_play`.

## Limitations and future work

- Policy only (no value head in MVP); optional value from `winner` later.
- Single dataset; no re-download. Legal move checks at parse time and at inference (masking).
- UCI is optional; CLI is required.
