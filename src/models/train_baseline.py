#!/usr/bin/env python3
"""
Phase 5 (minimal): Load train/val parquet, encode FEN + move, train small MLP, report val accuracy.
CPU-friendly; does not modify Phase 2-4 files.
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import torch
import torch.nn as nn

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from src.config import EXAMPLES_TRAIN, EXAMPLES_VAL
from src.chess.representation import fen_to_vector, FEATURE_LEN
from src.chess.move_encoding import uci_to_index, MOVES_SIZE

# Training knobs (minimal)
MAX_TRAIN_SAMPLES = 200_000
MAX_VAL_SAMPLES = 20_000
BATCH_SIZE = 1024
EPOCHS = 2
LR = 1e-3
DEVICE = torch.device("cpu")


def build_xy(df: pd.DataFrame, max_samples: int | None) -> tuple[np.ndarray, np.ndarray]:
    """Build feature matrix X and label vector y from parquet."""
    if max_samples is not None and len(df) > max_samples:
        df = df.sample(n=max_samples, random_state=42)
    X_list = []
    y_list = []
    for _, row in df.iterrows():
        try:
            x = fen_to_vector(row["fen"])
            idx = uci_to_index(row["target_move_uci"])
            X_list.append(x)
            y_list.append(idx)
        except Exception:
            continue
    return np.stack(X_list, axis=0).astype(np.float32), np.array(y_list, dtype=np.int64)


class SmallMLP(nn.Module):
    def __init__(self, input_dim: int = FEATURE_LEN, hidden: int = 256, num_classes: int = MOVES_SIZE):
        super().__init__()
        self.fc1 = nn.Linear(input_dim, hidden)
        self.fc2 = nn.Linear(hidden, num_classes)
        self.relu = nn.ReLU()

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        x = self.relu(self.fc1(x))
        return self.fc2(x)


def main():
    if not EXAMPLES_TRAIN.exists() or not EXAMPLES_VAL.exists():
        print("ERROR: Run pipeline first (build_examples, splits). Missing train/val parquet.")
        sys.exit(1)

    print("Loading train parquet...")
    df_train = pd.read_parquet(EXAMPLES_TRAIN, columns=["fen", "target_move_uci"])
    print("Loading val parquet...")
    df_val = pd.read_parquet(EXAMPLES_VAL, columns=["fen", "target_move_uci"])

    print("Building train X, y...")
    X_train, y_train = build_xy(df_train, MAX_TRAIN_SAMPLES)
    print("Building val X, y...")
    X_val, y_val = build_xy(df_val, MAX_VAL_SAMPLES)

    n_train, n_val = X_train.shape[0], X_val.shape[0]
    print(f"Train samples: {n_train}, Val samples: {n_val}, Features: {FEATURE_LEN}, Classes: {MOVES_SIZE}")

    model = SmallMLP().to(DEVICE)
    opt = torch.optim.Adam(model.parameters(), lr=LR)
    loss_fn = nn.CrossEntropyLoss()

    # Train
    for epoch in range(EPOCHS):
        model.train()
        perm = np.random.permutation(n_train)
        total_loss = 0.0
        n_batches = 0
        for start in range(0, n_train, BATCH_SIZE):
            end = min(start + BATCH_SIZE, n_train)
            idx = perm[start:end]
            x = torch.from_numpy(X_train[idx]).to(DEVICE)
            y = torch.from_numpy(y_train[idx]).to(DEVICE)
            opt.zero_grad()
            logits = model(x)
            loss = loss_fn(logits, y)
            loss.backward()
            opt.step()
            total_loss += loss.item()
            n_batches += 1
        print(f"Epoch {epoch + 1}/{EPOCHS} train_loss={total_loss / n_batches:.4f}")

    # Val accuracy
    model.eval()
    correct = 0
    with torch.no_grad():
        for start in range(0, n_val, BATCH_SIZE):
            end = min(start + BATCH_SIZE, n_val)
            x = torch.from_numpy(X_val[start:end]).to(DEVICE)
            y = y_val[start:end]
            logits = model(x)
            pred = logits.argmax(dim=1).cpu().numpy()
            correct += (pred == y).sum()
    val_acc = correct / n_val
    print(f"Val accuracy (top-1): {val_acc:.4f} ({correct}/{n_val})")


if __name__ == "__main__":
    main()
