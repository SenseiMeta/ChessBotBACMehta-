"""
Board representation: board -> torch tensor for policy model.
12 piece planes (6 types x 2 colors) 8x8: [P,N,B,R,Q,K] white then black.
Plus 4 scalar features as extra planes:
  - plane 12: side-to-move (1 = white, 0 = black), broadcast 8x8
  - planes 13-16: castling rights (white K, white Q, black K, black Q), each 8x8
  - planes 17-24: en-passant file one-hot (8 files a-h), one plane per file
Total: 25 planes, shape (25, 8, 8). Documented and CPU-friendly.
"""
import torch
import chess

# Piece order: PAWN, KNIGHT, BISHOP, ROOK, QUEEN, KING
PIECE_TYPES = [chess.PAWN, chess.KNIGHT, chess.BISHOP, chess.ROOK, chess.QUEEN, chess.KING]
BOARD_SIZE = 8
NUM_PIECE_PLANES = 12
NUM_EXTRA_PLANES = 13  # 1 side + 4 castling + 8 en passant
NUM_PLANES = NUM_PIECE_PLANES + NUM_EXTRA_PLANES  # 25


def board_to_tensor(board: chess.Board) -> torch.FloatTensor:
    """
    Encode board to a tensor of shape (25, 8, 8).
    Planes 0-5: white P, N, B, R, Q, K (1 where piece is).
    Planes 6-11: black P, N, B, R, Q, K.
    Plane 12: side to move (1 = white, 0 = black), full 8x8.
    Planes 13-16: castling (white K, white Q, black K, black Q), full 8x8.
    Planes 17-24: en passant file one-hot (file 0..7 = a..h), one 8x8 plane per file.
    """
    out = torch.zeros(NUM_PLANES, BOARD_SIZE, BOARD_SIZE, dtype=torch.float32)
    for color_idx, color in enumerate([chess.WHITE, chess.BLACK]):
        for pt_idx, pt in enumerate(PIECE_TYPES):
            plane = color_idx * 6 + pt_idx
            for sq in board.pieces(pt, color):
                r, c = sq // 8, sq % 8
                out[plane, r, c] = 1.0

    # Side to move (plane 12)
    out[12, :, :] = 1.0 if board.turn == chess.WHITE else 0.0

    # Castling (planes 13-16): white K, white Q, black K, black Q
    if board.has_kingside_castling_rights(chess.WHITE):
        out[13, :, :] = 1.0
    if board.has_queenside_castling_rights(chess.WHITE):
        out[14, :, :] = 1.0
    if board.has_kingside_castling_rights(chess.BLACK):
        out[15, :, :] = 1.0
    if board.has_queenside_castling_rights(chess.BLACK):
        out[16, :, :] = 1.0

    # En passant file (planes 17-24): ep_square file 0..7 -> plane 17+file
    if board.ep_square is not None:
        f = chess.square_file(board.ep_square)
        out[17 + f, :, :] = 1.0

    return out


def fen_to_tensor(fen: str) -> torch.FloatTensor:
    """Parse FEN and return (25, 8, 8) tensor."""
    board = chess.Board(fen)
    return board_to_tensor(board)
