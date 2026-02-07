"""
Sanity checks for chess games: parse move list (SAN), validate legality.
Used by ingest.py and build_examples.py.
"""
from typing import List, Tuple, Optional
import chess

def parse_move_list_san(moves_str: str) -> Tuple[Optional[chess.Board], List[chess.Move], Optional[str]]:
    if moves_str is None or not str(moves_str).strip():
        return None, [], "empty moves"

    board = chess.Board()
    moves: List[chess.Move] = []
    tokens = str(moves_str).strip().split()

    for i, token in enumerate(tokens):
        token = token.strip()
        if not token:
            continue

        # ignore result tokens if they appear
        if token in ("1-0", "0-1", "1/2-1/2", "*"):
            break

        try:
            move = board.parse_san(token)
        except Exception as e:
            return None, [], f"move {i} ({token!r}): parse_error: {type(e).__name__}: {e}"

        if not board.is_legal(move):
            return None, [], f"move {i} ({token!r}): illegal"

        board.push(move)
        moves.append(move)

    if not moves:
        return None, [], "empty_after_parse"

    return board, moves, None

def game_to_uci_moves(moves: List[chess.Move]) -> List[str]:
    return [m.uci() for m in moves]
