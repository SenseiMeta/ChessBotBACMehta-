"""
Baselines: random legal move and heuristic 1-ply material.
"""
import random
from typing import Optional
import chess

PIECE_VAL = {
    chess.PAWN: 1,
    chess.KNIGHT: 3,
    chess.BISHOP: 3,
    chess.ROOK: 5,
    chess.QUEEN: 9,
}

def material_for_white(board: chess.Board) -> int:
    score = 0
    for pt, v in PIECE_VAL.items():
        score += v * len(board.pieces(pt, chess.WHITE))
        score -= v * len(board.pieces(pt, chess.BLACK))
    return score

def random_legal_move(board: chess.Board, seed: Optional[int] = None) -> chess.Move:
    moves = list(board.legal_moves)
    if not moves:
        raise ValueError("no legal moves")
    rng = random.Random(seed) if seed is not None else random
    return rng.choice(moves)

def heuristic_1ply_move(board: chess.Board) -> chess.Move:
    moves = list(board.legal_moves)
    if not moves:
        raise ValueError("no legal moves")

    maximizing = board.turn == chess.WHITE
    best_move = moves[0]
    best_score = -10**9 if maximizing else 10**9

    for mv in moves:
        b2 = board.copy(stack=False)
        b2.push(mv)
        score = material_for_white(b2)

        if maximizing:
            if score > best_score:
                best_score = score
                best_move = mv
        else:
            if score < best_score:
                best_score = score
                best_move = mv

    return best_move
