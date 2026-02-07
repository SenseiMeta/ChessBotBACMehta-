#!/usr/bin/env python3
"""
Phase 1: Inspect the Kaggle chess games.csv.
- Loads CSV (chunked if huge).
- Prints row count, columns, dtypes, missingness, head(10), random sample(5).
- Detects chess-related fields: PGN, move list (SAN/UCI/LAN), FEN, result, ratings, etc.
Run from project root: python -m src.data.inspect_csv
"""
import sys
from pathlib import Path

import pandas as pd
import numpy as np

# Add project root
PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from src.config import RAW_DIR, GAMES_CSV, DOWNLOADS_GAMES_CSV


def find_csv_path():
    """Use data/raw/games.csv if present; else ~/Downloads/games.csv."""
    if GAMES_CSV.exists():
        return GAMES_CSV
    if DOWNLOADS_GAMES_CSV.exists():
        return DOWNLOADS_GAMES_CSV
    return None


def main():
    csv_path = find_csv_path()
    if csv_path is None:
        print("ERROR: games.csv not found.")
        print("  Tried:", GAMES_CSV)
        print("  Tried:", DOWNLOADS_GAMES_CSV)
        print("\nTo fix: copy games.csv into the project:")
        print("  cp ~/Downloads/games.csv", RAW_DIR, "/")
        sys.exit(1)

    print("=" * 60)
    print("DATASET INSPECTION —", csv_path)
    print("=" * 60)

    # Row count: try full load first; if memory issue, use chunks
    try:
        df_full = pd.read_csv(csv_path, nrows=0)
        total_rows = sum(1 for _ in open(csv_path, "rb")) - 1  # minus header
        print("\n[Row count] (line count):", total_rows)
    except Exception as e:
        print("\n[Row count] Error:", e)
        total_rows = None

    # Load sample for schema (use chunks if file is huge)
    CHUNK_ROWS = 50_000
    if total_rows is not None and total_rows > 100_000:
        reader = pd.read_csv(csv_path, chunksize=CHUNK_ROWS)
        df = next(reader)
        print("(Loaded first", len(df), "rows for schema/sample)")
    else:
        df = pd.read_csv(csv_path)
        print("\n[Rows loaded]:", len(df))

    print("\n--- COLUMN NAMES ---")
    print(list(df.columns))

    print("\n--- DTYPES ---")
    print(df.dtypes.to_string())

    print("\n--- MISSINGNESS PER COLUMN ---")
    missing = df.isnull().sum()
    for col in df.columns:
        pct = 100.0 * missing[col] / len(df) if len(df) else 0
        print(f"  {col}: {missing[col]} ({pct:.1f}%)")

    print("\n--- HEAD(10) ---")
    pd.set_option("display.max_columns", None)
    pd.set_option("display.width", 200)
    pd.set_option("display.max_colwidth", 80)
    print(df.head(10).to_string())

    print("\n--- RANDOM SAMPLE (5 rows) ---")
    if len(df) >= 5:
        rng = np.random.default_rng(42)
        idx = rng.choice(len(df), size=5, replace=False)
        print(df.iloc[idx].to_string())

    # --- Chess field detection ---
    print("\n" + "=" * 60)
    print("CHESS FIELD DETECTION")
    print("=" * 60)

    cols_lower = [c.lower() for c in df.columns]
    # PGN: full game as PGN text
    pgn_cols = [c for c in df.columns if "pgn" in c.lower() or c.lower() == "moves"]
    if "moves" in df.columns:
        print("\n[Move list] Column 'moves' exists.")
        sample_moves = df["moves"].dropna().iloc[0] if len(df["moves"].dropna()) else ""
        print("  Sample (first 200 chars):", repr(sample_moves[:200]))
        # Detect format: space-separated tokens look like SAN (e.g. "e4 e5 Nf3")
        tokens = str(sample_moves).split()
        print("  First 5 tokens:", tokens[:5])
        print("  Inferred: space-separated SAN move list (no PGN headers)")
    else:
        print("\n[Move list] No 'moves' column found.")
    if pgn_cols and "moves" not in str(pgn_cols):
        print("  PGN-related columns:", pgn_cols)

    # FEN
    fen_cols = [c for c in df.columns if "fen" in c.lower()]
    print("\n[FEN]:", fen_cols if fen_cols else "No FEN column")

    # Result
    result_cols = [c for c in df.columns if "result" in c.lower() or c == "winner"]
    if "winner" in df.columns:
        print("\n[Result/Winner] Column 'winner' exists. Values:", df["winner"].dropna().unique().tolist())
    else:
        print("\n[Result]:", result_cols if result_cols else "No result/winner column")

    # Ratings
    rating_cols = [c for c in df.columns if "rating" in c.lower()]
    print("\n[Ratings]:", rating_cols)
    if "white_rating" in df.columns:
        print("  white_rating sample:", df["white_rating"].dropna().head(3).tolist())
    if "black_rating" in df.columns:
        print("  black_rating sample:", df["black_rating"].dropna().head(3).tolist())

    # Time control, opening, termination
    if "increment_code" in df.columns:
        print("\n[Time control] increment_code:", df["increment_code"].dropna().unique()[:5].tolist())
    if "opening_eco" in df.columns:
        print("\n[Opening] opening_eco sample:", df["opening_eco"].dropna().unique()[:5].tolist())
    if "opening_name" in df.columns:
        print("  opening_name sample:", df["opening_name"].dropna().iloc[0][:80] if len(df) else "")
    if "victory_status" in df.columns:
        print("\n[Termination] victory_status:", df["victory_status"].dropna().unique().tolist())

    print("\n" + "=" * 60)
    print("Inspection complete. Use reports/dataset_summary.md for the written report.")
    print("=" * 60)
    return csv_path


if __name__ == "__main__":
    main()
