#!/usr/bin/env python3
"""
Dataset summary stats: games parsed, example counts, plies per game, W/D/L, top openings, ratings.
Writes to reports/dataset_summary.md (overwrite stats section cleanly).
"""
import sys
from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from src.config import GAMES_CLEAN_PATH, EXAMPLES_ALL, EXAMPLES_TRAIN, EXAMPLES_VAL, EXAMPLES_TEST, REPORTS_DIR


def main():
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    report_path = REPORTS_DIR / "dataset_summary.md"

    lines = []

    if GAMES_CLEAN_PATH.exists():
        df_games = pd.read_parquet(GAMES_CLEAN_PATH)
        n_games = len(df_games)
        lines.append("# Dataset summary")
        lines.append("")
        lines.append("## Games (games_clean.parquet)")
        lines.append(f"- Number of games parsed: **{n_games}**")
        if "winner" in df_games.columns:
            wdl = df_games["winner"].value_counts()
            lines.append("- W/D/L: " + ", ".join(f"{k}={v}" for k, v in wdl.items()))
        if "num_plies" in df_games.columns:
            plies = df_games["num_plies"]
            lines.append(f"- Plies per game: min={plies.min()}, max={plies.max()}, mean={plies.mean():.1f}")
        if "white_rating" in df_games.columns and "black_rating" in df_games.columns:
            wr = df_games["white_rating"]
            br = df_games["black_rating"]
            lines.append(f"- White rating: min={wr.min()}, max={wr.max()}, mean={wr.mean():.0f}")
            lines.append(f"- Black rating: min={br.min()}, max={br.max()}, mean={br.mean():.0f}")
        if "opening_eco" in df_games.columns:
            top = df_games["opening_eco"].value_counts().head(20)
            lines.append("- Top 20 openings (ECO):")
            for eco, count in top.items():
                lines.append(f"  - {eco}: {count}")
        lines.append("")
    else:
        lines.append("# Dataset summary")
        lines.append("Run ingest first to generate games_clean.parquet.")
        lines.append("")

    if EXAMPLES_ALL.exists():
        df_ex = pd.read_parquet(EXAMPLES_ALL)
        lines.append("## Examples (examples_all.parquet)")
        lines.append(f"- Total examples: **{len(df_ex)}**")
        lines.append(f"- Unique games: **{df_ex['game_id'].nunique()}**")
        if "ply_in_game" in df_ex.columns:
            lines.append(f"- Ply in game: min={df_ex['ply_in_game'].min()}, max={df_ex['ply_in_game'].max()}")
        lines.append("")
    else:
        lines.append("Run build_examples and splits to generate example parquets.")
        lines.append("")

    if EXAMPLES_TRAIN.exists() and EXAMPLES_VAL.exists() and EXAMPLES_TEST.exists():
        tr = pd.read_parquet(EXAMPLES_TRAIN)
        va = pd.read_parquet(EXAMPLES_VAL)
        te = pd.read_parquet(EXAMPLES_TEST)
        lines.append("## Splits (by game, no overlap)")
        lines.append(f"- Train: {len(tr)} examples, {tr['game_id'].nunique()} games")
        lines.append(f"- Val:   {len(va)} examples, {va['game_id'].nunique()} games")
        lines.append(f"- Test:  {len(te)} examples, {te['game_id'].nunique()} games")
        overlap = set(tr["game_id"]) & set(va["game_id"]) | set(tr["game_id"]) & set(te["game_id"]) | set(va["game_id"]) & set(te["game_id"])
        lines.append(f"- Overlap check: {len(overlap)} overlapping game_ids (should be 0)")
        lines.append("")

    report_path.write_text("\n".join(lines), encoding="utf-8")
    print("Wrote", report_path)


if __name__ == "__main__":
    main()
