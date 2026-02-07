#!/usr/bin/env python3
"""
Phase 2: Ingest games.csv — load, validate required fields, parse games (SAN -> legal replay),
drop bad rows, write games_clean.parquet.
Requires: data/raw/games.csv (copy from ~/Downloads if needed).
"""
import sys
from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from src.config import GAMES_CSV, GAMES_CLEAN_PATH, PROCESSED_DIR, DOWNLOADS_GAMES_CSV
from src.data.sanity_checks import parse_move_list_san, game_to_uci_moves

REQUIRED_COLUMNS = ["id", "moves", "winner", "turns"]


def _csv_path():
    if GAMES_CSV.exists():
        return GAMES_CSV
    if DOWNLOADS_GAMES_CSV.exists():
        return DOWNLOADS_GAMES_CSV
    return None


def main():
    csv_path = _csv_path()
    if csv_path is None:
        print("ERROR: games.csv not found at", GAMES_CSV, "or", DOWNLOADS_GAMES_CSV)
        print("Copy it: cp ~/Downloads/games.csv", GAMES_CSV.parent, "/")
        sys.exit(1)

    print("Loading CSV from", csv_path, "...")
    df = pd.read_csv(csv_path)

    for col in REQUIRED_COLUMNS:
        if col not in df.columns:
            print("ERROR: required column missing:", col)
            sys.exit(1)

    total_rows = len(df)
    print("Total rows:", total_rows)

    # Parse each game; keep only those that parse fully and legally
    parsed_ok = []
    drop_reasons = {}

    for idx, row in df.iterrows():
        moves_str = row["moves"]
        board, moves, err = parse_move_list_san(moves_str)
        if err is not None:
            drop_reasons[err] = drop_reasons.get(err, 0) + 1
            continue
        if not moves:
            drop_reasons["empty_after_parse"] = drop_reasons.get("empty_after_parse", 0) + 1
            continue
        # Optional: sanity check turns vs len(moves). Dataset 'turns' = full moves; len(moves) = half-moves
        # We keep the game and store UCI move list for downstream
        uci_moves = game_to_uci_moves(moves)
        clean_row = row.to_dict()
        clean_row["uci_moves"] = " ".join(uci_moves)
        clean_row["num_plies"] = len(moves)
        parsed_ok.append(clean_row)

    df_clean = pd.DataFrame(parsed_ok)
    n_ok = len(df_clean)
    n_dropped = total_rows - n_ok

    print("Parsed OK:", n_ok)
    print("Dropped:", n_dropped)
    if drop_reasons:
        print("Drop reasons:")
        for reason, count in sorted(drop_reasons.items(), key=lambda x: -x[1]):
            print(" ", count, reason)

    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    # Parquet doesn't support list/object columns the same everywhere; keep uci_moves as string
    df_clean.to_parquet(GAMES_CLEAN_PATH, index=False)
    print("Wrote", GAMES_CLEAN_PATH)

    # Expected output summary
    print("\n--- Summary ---")
    print("Input rows:", total_rows)
    print("Output rows:", n_ok)
    print("Output columns:", list(df_clean.columns))


if __name__ == "__main__":
    main()
