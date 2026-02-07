#!/usr/bin/env python3
"""
Split examples by game_id (not by row) to avoid train/val/test leakage.
Reads examples_all.parquet, assigns each game_id to train/val/test, writes
examples_train.parquet, examples_val.parquet, examples_test.parquet.
"""
import sys
from pathlib import Path
import pandas as pd
import numpy as np

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from src.config import EXAMPLES_ALL, EXAMPLES_TRAIN, EXAMPLES_VAL, EXAMPLES_TEST, PROCESSED_DIR

SPLIT_SEED = 42
TRAIN_FRAC = 0.8
VAL_FRAC = 0.1
TEST_FRAC = 0.1

def main():
    if not EXAMPLES_ALL.exists():
        print("ERROR: Run build_examples first. Missing", EXAMPLES_ALL)
        sys.exit(1)

    print("Loading", EXAMPLES_ALL)
    df = pd.read_parquet(EXAMPLES_ALL)

    game_ids = list(df["game_id"].unique())
    rng = np.random.default_rng(SPLIT_SEED)
    rng.shuffle(game_ids)

    n = len(game_ids)
    n_train = int(n * TRAIN_FRAC)
    n_val = int(n * VAL_FRAC)

    train_ids = set(game_ids[:n_train])
    val_ids = set(game_ids[n_train:n_train + n_val])
    test_ids = set(game_ids[n_train + n_val:])

    df_train = df[df["game_id"].isin(train_ids)]
    df_val = df[df["game_id"].isin(val_ids)]
    df_test = df[df["game_id"].isin(test_ids)]

    overlap = (train_ids & val_ids) | (train_ids & test_ids) | (val_ids & test_ids)
    assert len(overlap) == 0, f"Split overlap: {len(overlap)}"

    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    df_train.to_parquet(EXAMPLES_TRAIN, index=False)
    df_val.to_parquet(EXAMPLES_VAL, index=False)
    df_test.to_parquet(EXAMPLES_TEST, index=False)

    print("Train:", len(df_train), "examples,", len(train_ids), "games ->", EXAMPLES_TRAIN)
    print("Val:  ", len(df_val), "examples,", len(val_ids), "games ->", EXAMPLES_VAL)
    print("Test: ", len(df_test), "examples,", len(test_ids), "games ->", EXAMPLES_TEST)

if __name__ == "__main__":
    main()
