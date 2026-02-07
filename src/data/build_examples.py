#!/usr/bin/env python3
"""
Phase 3: Build training examples (position -> next move) from games_clean.parquet.
For each game: replay UCI moves, emit (game_id, fen, side_to_move, target_move_uci, ply_in_game).
Output: data/processed/examples_all.parquet (splits.py then splits by game_id).
"""
import sys
from pathlib import Path

import pandas as pd
import chess

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from src.config import GAMES_CLEAN_PATH, EXAMPLES_ALL, PROCESSED_DIR


def build_examples_from_game(game_id: str, uci_moves_str: str, min_ply_depth: int = 0) -> list[dict]:
    if not uci_moves_str or not str(uci_moves_str).strip():
        return []
    tokens = str(uci_moves_str).strip().split()
    if not tokens:
        return []

    board = chess.Board()
    examples: list[dict] = []
    for ply_zero_indexed, uci in enumerate(tokens):
        try:
            move = board.parse_uci(uci)
        except Exception:
            return []
        if not board.is_legal(move):
            return []
        if ply_zero_indexed >= min_ply_depth:
            examples.append({
                "game_id": game_id,
                "fen": board.fen(),
                "side_to_move": "white" if board.turn else "black",
                "target_move_uci": uci,
                "ply_in_game": ply_zero_indexed,
            })
        board.push(move)
    return examples


def main():
    if not GAMES_CLEAN_PATH.exists():
        print("ERROR: Run ingest first. Missing", GAMES_CLEAN_PATH)
        sys.exit(1)

    print("Loading", GAMES_CLEAN_PATH)
    df = pd.read_parquet(GAMES_CLEAN_PATH)

    min_ply_depth = 0
    min_turns = 2
    all_examples: list[dict] = []

    for _, row in df.iterrows():
        if row.get("turns", 0) < min_turns:
            continue

        uci_str = row.get("uci_moves")
        if uci_str is None or (isinstance(uci_str, float) and pd.isna(uci_str)) or not str(uci_str).strip():
            from src.data.sanity_checks import parse_move_list_san, game_to_uci_moves
            _, moves, err = parse_move_list_san(row["moves"])
            if err or not moves:
                continue
            uci_str = " ".join(game_to_uci_moves(moves))
        else:
            uci_str = str(uci_str)

        examples = build_examples_from_game(
            game_id=row["id"],
            uci_moves_str=uci_str,
            min_ply_depth=min_ply_depth,
        )
        all_examples.extend(examples)

    out_df = pd.DataFrame(all_examples)
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    out_df.to_parquet(EXAMPLES_ALL, index=False)
    print("Wrote", EXAMPLES_ALL, "with", len(out_df), "examples from", df["id"].nunique(), "games")


if __name__ == "__main__":
    main()
