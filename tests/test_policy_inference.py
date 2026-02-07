"""
Test that select_policy_move always returns a legal move (e.g. from start position).
Uses random logits or tiny dummy model.
"""
import sys
from pathlib import Path

import chess
import torch

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT))

from src.chess.policy_bot import select_policy_move
from src.chess.model import PolicyCNN
from src.chess.representation import NUM_PLANES


def test_select_policy_move_returns_legal_from_start():
    board = chess.Board()
    # Dummy model with random weights (num_moves must match vocab size for decode_idx)
    num_moves = 1968
    model = PolicyCNN(in_planes=NUM_PLANES, num_moves=num_moves)
    model.eval()
    # Fake vocab: first 20 moves as e2e4, e7e5, ... we need real UCI strings. Use minimal vocab.
    idx_to_move = [m.uci() for m in list(board.legal_moves)[:20]]
    while len(idx_to_move) < num_moves:
        idx_to_move.append("a1a1")
    move_to_idx = {uci: i for i, uci in enumerate(idx_to_move)}
    mv = select_policy_move(board, model, move_to_idx, idx_to_move, topk=50)
    assert mv in board.legal_moves
    assert board.is_legal(mv)


def test_select_policy_move_legal_after_one_move():
    board = chess.Board()
    board.push_uci("e2e4")
    num_moves = 1968
    model = PolicyCNN(in_planes=NUM_PLANES, num_moves=num_moves)
    idx_to_move = [m.uci() for m in list(board.legal_moves)[:30]]
    while len(idx_to_move) < num_moves:
        idx_to_move.append("a1a1")
    move_to_idx = {uci: i for i, uci in enumerate(idx_to_move)}
    mv = select_policy_move(board, model, move_to_idx, idx_to_move, topk=50)
    assert mv in board.legal_moves
