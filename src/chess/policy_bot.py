"""
Policy bot: select move from model logits by picking highest-probability legal move in top-k.
Fallback to random_legal_move if none legal.
"""
import chess
import torch

from src.chess.baselines import random_legal_move
from src.chess.representation import board_to_tensor
from src.chess.move_encoding import decode_idx


def select_policy_move(
    board: chess.Board,
    model: torch.nn.Module,
    move_to_idx: dict[str, int],
    idx_to_move: list[str],
    topk: int = 50,
    device: torch.device | None = None,
) -> chess.Move:
    """
    Get model logits, softmax, take topk indices, decode to UCI; return first legal move.
    If none of topk is legal, fallback to random_legal_move.
    """
    if device is None:
        device = next(model.parameters()).device
    model.eval()
    with torch.no_grad():
        x = board_to_tensor(board).unsqueeze(0).to(device)
        logits = model(x)
        probs = torch.softmax(logits, dim=1)
        _, indices = torch.topk(probs, min(topk, probs.shape[1]), dim=1)

    legal_uci = {m.uci() for m in board.legal_moves}
    for idx in indices[0].tolist():
        if idx < 0 or idx >= len(idx_to_move):
            continue
        uci = decode_idx(idx, idx_to_move)
        if uci in legal_uci:
            return board.parse_uci(uci)
    return random_legal_move(board)
