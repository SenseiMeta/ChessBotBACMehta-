"""
Move encoding: vocabulary of UCI moves built from TRAIN set only.
Saves vocab to data/processed/move_vocab.json. Inference uses same mapping.
"""
from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

from src.config import MOVE_VOCAB_PATH, PROCESSED_DIR, EXAMPLES_TRAIN


def build_vocab_from_series(uci_series: pd.Series, save_path: Path | None = None) -> tuple[dict[str, int], list[str]]:
    """Build vocab from a series of UCI strings; save to save_path if given. Returns (move_to_idx, idx_to_move)."""
    vocab_list = sorted(uci_series.dropna().astype(str).unique().tolist())
    move_to_idx = {uci: i for i, uci in enumerate(vocab_list)}
    idx_to_move = list(vocab_list)
    if save_path is not None:
        save_path.parent.mkdir(parents=True, exist_ok=True)
        with open(save_path, "w") as f:
            json.dump(vocab_list, f, indent=0)
    return move_to_idx, idx_to_move


def build_or_load_vocab(train_parquet_path: Path | None = None) -> tuple[dict[str, int], list[str]]:
    """
    Build vocab from train parquet (unique target_move_uci) or load from move_vocab.json.
    Returns (move_to_idx, idx_to_move) where idx_to_move[i] is the UCI string for index i.
    """
    path = train_parquet_path or EXAMPLES_TRAIN
    if MOVE_VOCAB_PATH.exists():
        with open(MOVE_VOCAB_PATH) as f:
            vocab_list = json.load(f)
        move_to_idx = {uci: i for i, uci in enumerate(vocab_list)}
        idx_to_move = list(vocab_list)
        return move_to_idx, idx_to_move

    if not path.exists():
        raise FileNotFoundError(f"Train parquet not found: {path}. Run pipeline first.")

    df = pd.read_parquet(path, columns=["target_move_uci"])
    move_to_idx, idx_to_move = build_vocab_from_series(df["target_move_uci"], MOVE_VOCAB_PATH)
    return move_to_idx, idx_to_move


def encode_move(move_uci: str, move_to_idx: dict[str, int]) -> int:
    """Encode UCI string to index. Returns -1 if unknown."""
    return move_to_idx.get(move_uci.strip(), -1)


def decode_idx(idx: int, idx_to_move: list[str]) -> str:
    """Decode index to UCI string."""
    if idx < 0 or idx >= len(idx_to_move):
        raise ValueError(f"idx {idx} out of range [0, {len(idx_to_move)})")
    return idx_to_move[idx]
