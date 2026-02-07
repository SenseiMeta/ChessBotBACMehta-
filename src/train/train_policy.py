#!/usr/bin/env python3
"""
Train policy model: load train/val parquet, encode FEN + move (vocab), train CE, save policy.pt + policy_meta.json.
Optional --min_rating: filter to games where both players >= min_rating (join games_clean).
"""
import argparse
import json
import random
import sys
from pathlib import Path

import pandas as pd
import torch

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from src.config import (
    EXAMPLES_TRAIN,
    EXAMPLES_VAL,
    GAMES_CLEAN_PATH,
    MOVE_VOCAB_PATH,
    PROCESSED_DIR,
    POLICY_MODEL_PATH,
    POLICY_META_PATH,
    REPORTS_DIR,
)
from src.chess.representation import fen_to_tensor, NUM_PLANES
from src.chess.move_encoding import build_vocab_from_series, encode_move
from src.chess.model import PolicyCNN


def filter_by_rating(df: pd.DataFrame, min_rating: int) -> pd.DataFrame:
    if not GAMES_CLEAN_PATH.exists():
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
    ap.add_argument("--epochs", type=int, default=2)
    ap.add_argument("--batch_size", type=int, default=256)
    ap.add_argument("--lr", type=float, default=1e-3)
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--min_rating", type=int, default=None, help="Filter train/val to both players >= this")
    ap.add_argument("--max_train", type=int, default=None, help="Cap train samples for quick runs")
    ap.add_argument("--max_val", type=int, default=None, help="Cap val samples")
    args = ap.parse_args()

    random.seed(args.seed)
    torch.manual_seed(args.seed)

    if not EXAMPLES_TRAIN.exists() or not EXAMPLES_VAL.exists():
        print("ERROR: Run pipeline first (build_examples, splits).")
        sys.exit(1)

    df_train = pd.read_parquet(EXAMPLES_TRAIN, columns=["game_id", "fen", "target_move_uci"])
    df_val = pd.read_parquet(EXAMPLES_VAL, columns=["game_id", "fen", "target_move_uci"])

    if args.min_rating is not None:
        df_train = filter_by_rating(df_train, args.min_rating)
        df_val = filter_by_rating(df_val, args.min_rating)
        print(f"After min_rating={args.min_rating}: train={len(df_train)}, val={len(df_val)}")
    if args.max_train is not None:
        df_train = df_train.sample(n=min(args.max_train, len(df_train)), random_state=args.seed)
    if args.max_val is not None:
        df_val = df_val.sample(n=min(args.max_val, len(df_val)), random_state=args.seed)

    # Build vocab from (filtered) train only and save
    move_to_idx, idx_to_move = build_vocab_from_series(df_train["target_move_uci"], MOVE_VOCAB_PATH)
    num_moves = len(idx_to_move)
    print(f"Vocab size: {num_moves}")

    # Build train tensors (drop unknown moves)
    X_train, y_train = [], []
    for _, row in df_train.iterrows():
        idx = encode_move(row["target_move_uci"], move_to_idx)
        if idx < 0:
            continue
        try:
            x = fen_to_tensor(row["fen"])
            X_train.append(x)
            y_train.append(idx)
        except Exception:
            continue
    X_train = torch.stack(X_train)
    y_train = torch.tensor(y_train, dtype=torch.long)
    n_train = X_train.shape[0]

    X_val, y_val = [], []
    for _, row in df_val.iterrows():
        idx = encode_move(row["target_move_uci"], move_to_idx)
        if idx < 0:
            continue
        try:
            x = fen_to_tensor(row["fen"])
            X_val.append(x)
            y_val.append(idx)
        except Exception:
            continue
    X_val = torch.stack(X_val) if X_val else None
    y_val = torch.tensor(y_val, dtype=torch.long) if y_val else None
    n_val = len(y_val) if y_val is not None else 0

    print(f"Train samples: {n_train}, Val samples: {n_val}")

    model = PolicyCNN(in_planes=NUM_PLANES, num_moves=num_moves).to("cpu")
    opt = torch.optim.Adam(model.parameters(), lr=args.lr)
    loss_fn = torch.nn.CrossEntropyLoss()

    for epoch in range(args.epochs):
        model.train()
        perm = torch.randperm(n_train)
        total_loss = 0.0
        n_b = 0
        for start in range(0, n_train, args.batch_size):
            end = min(start + args.batch_size, n_train)
            idx = perm[start:end]
            x = X_train[idx]
            y = y_train[idx]
            opt.zero_grad()
            logits = model(x)
            loss = loss_fn(logits, y)
            loss.backward()
            opt.step()
            total_loss += loss.item()
            n_b += 1
        train_loss = total_loss / n_b

        # Val top-1 / top-5
        if X_val is not None and n_val > 0:
            model.eval()
            with torch.no_grad():
                logits = model(X_val)
                pred = logits.argmax(dim=1)
                top1 = (pred == y_val).float().mean().item()
                _, top5_idx = logits.topk(5, dim=1)
                top5 = (top5_idx == y_val.unsqueeze(1)).any(dim=1).float().mean().item()
            print(f"Epoch {epoch+1}/{args.epochs} train_loss={train_loss:.4f} val_top1={top1:.4f} val_top5={top5:.4f}")
        else:
            print(f"Epoch {epoch+1}/{args.epochs} train_loss={train_loss:.4f}")

    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    torch.save(model.state_dict(), POLICY_MODEL_PATH)
    meta = {
        "vocab_path": str(MOVE_VOCAB_PATH),
        "num_moves": num_moves,
        "in_planes": NUM_PLANES,
    }
    with open(POLICY_META_PATH, "w") as f:
        json.dump(meta, f, indent=2)
    print(f"Saved {POLICY_MODEL_PATH} and {POLICY_META_PATH}")


if __name__ == "__main__":
    main()
