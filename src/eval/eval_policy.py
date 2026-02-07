#!/usr/bin/env python3
"""
Evaluate policy: (1) val top-1/top-5 + legality rate of argmax; (2) W/D/L vs heuristic over N games.
Writes results to reports/eval_policy.json.
"""
import argparse
import json
import random
import sys
from pathlib import Path

import chess
import pandas as pd
import torch

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from src.config import (
    EXAMPLES_VAL,
    GAMES_CLEAN_PATH,
    MOVE_VOCAB_PATH,
    POLICY_META_PATH,
    POLICY_MODEL_PATH,
    REPORTS_DIR,
)
from src.chess.representation import fen_to_tensor, NUM_PLANES
from src.chess.move_encoding import encode_move, decode_idx
from src.chess.model import PolicyCNN
from src.chess.policy_bot import select_policy_move
from src.chess.baselines import heuristic_1ply_move


def load_vocab():
    with open(MOVE_VOCAB_PATH) as f:
        vocab_list = json.load(f)
    move_to_idx = {uci: i for i, uci in enumerate(vocab_list)}
    idx_to_move = list(vocab_list)
    return move_to_idx, idx_to_move


def filter_by_rating(df: pd.DataFrame, min_rating: int) -> pd.DataFrame:
    if not GAMES_CLEAN_PATH.exists() or min_rating is None:
        return df
    games = pd.read_parquet(GAMES_CLEAN_PATH, columns=["id", "white_rating", "black_rating"])
    merged = df.merge(games, left_on="game_id", right_on="id", how="left")
    ok = (
        (merged["white_rating"].fillna(0) >= min_rating)
        & (merged["black_rating"].fillna(0) >= min_rating)
    )
    return df.loc[merged.index[ok]].reset_index(drop=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n_games", type=int, default=50)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--min_rating", type=int, default=None)
    args = ap.parse_args()

    random.seed(args.seed)
    torch.manual_seed(args.seed)

    if not POLICY_MODEL_PATH.exists() or not POLICY_META_PATH.exists() or not MOVE_VOCAB_PATH.exists():
        print("ERROR: Train first. Missing policy.pt, policy_meta.json, or move_vocab.json.")
        sys.exit(1)

    with open(POLICY_META_PATH) as f:
        meta = json.load(f)
    num_moves = meta["num_moves"]
    move_to_idx, idx_to_move = load_vocab()
    model = PolicyCNN(in_planes=NUM_PLANES, num_moves=num_moves)
    model.load_state_dict(torch.load(POLICY_MODEL_PATH, map_location="cpu", weights_only=True))
    model.eval()

    device = torch.device("cpu")

    # 1) Validation top-1, top-5, legality rate of argmax
    df_val = pd.read_parquet(EXAMPLES_VAL, columns=["game_id", "fen", "target_move_uci"])
    if args.min_rating is not None:
        df_val = filter_by_rating(df_val, args.min_rating)
    n_val = min(len(df_val), 5000)
    df_val = df_val.sample(n=n_val, random_state=args.seed)

    top1_correct = 0
    top5_correct = 0
    argmax_legal = 0
    n_eval = 0
    for _, row in df_val.iterrows():
        target_idx = encode_move(row["target_move_uci"], move_to_idx)
        if target_idx < 0:
            continue
        try:
            board = chess.Board(row["fen"])
        except Exception:
            continue
        x = fen_to_tensor(row["fen"]).unsqueeze(0)
        with torch.no_grad():
            logits = model(x)
            pred_idx = logits.argmax(dim=1).item()
            _, top5_idx = logits.topk(5, dim=1)
        if pred_idx == target_idx:
            top1_correct += 1
        if target_idx in top5_idx[0].tolist():
            top5_correct += 1
        legal_uci = {m.uci() for m in board.legal_moves}
        if pred_idx < len(idx_to_move) and decode_idx(pred_idx, idx_to_move) in legal_uci:
            argmax_legal += 1
        n_eval += 1

    val_top1 = top1_correct / n_eval if n_eval else 0
    val_top5 = top5_correct / n_eval if n_eval else 0
    legality_rate = argmax_legal / n_eval if n_eval else 0

    # 2) W/D/L vs heuristic
    n_games = args.n_games
    n_white = n_games // 2
    n_black = n_games - n_white
    wins_ml = 0
    wins_heur = 0
    draws = 0

    for i in range(n_games):
        board = chess.Board()
        ml_plays_white = i < n_white
        while not board.is_game_over(claim_draw=True):
            if board.turn == chess.WHITE:
                is_ml = ml_plays_white
            else:
                is_ml = not ml_plays_white
            if is_ml:
                mv = select_policy_move(board, model, move_to_idx, idx_to_move, topk=50, device=device)
            else:
                mv = heuristic_1ply_move(board)
            board.push(mv)
        result = board.result(claim_draw=True)
        if result == "1/2-1/2":
            draws += 1
        elif (result == "1-0" and ml_plays_white) or (result == "0-1" and not ml_plays_white):
            wins_ml += 1
        else:
            wins_heur += 1

    out = {
        "val_top1": val_top1,
        "val_top5": val_top5,
        "val_legality_rate": legality_rate,
        "val_n": n_eval,
        "vs_heuristic": {
            "n_games": n_games,
            "ml_wins": wins_ml,
            "heuristic_wins": wins_heur,
            "draws": draws,
        },
    }
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    out_path = REPORTS_DIR / "eval_policy.json"
    with open(out_path, "w") as f:
        json.dump(out, f, indent=2)
    print("Val top-1:", val_top1, "top-5:", val_top5, "legality rate:", legality_rate)
    print("Vs heuristic: ML wins", wins_ml, "Heur wins", wins_heur, "Draws", draws)
    print("Wrote", out_path)


if __name__ == "__main__":
    main()
