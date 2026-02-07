#!/usr/bin/env python3
"""
CLI human vs bot. --mode {random,heuristic} --you {white,black} [--fen FEN].
Accept SAN first, fallback to UCI. Validate legality. Bot uses chosen baseline.
"""
import argparse
import sys
from pathlib import Path
import chess

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(REPO_ROOT))

from src.chess.baselines import random_legal_move, heuristic_1ply_move

def parse_user_move(board: chess.Board, text: str) -> chess.Move:
    text = (text or "").strip()
    if not text:
        raise ValueError("empty move")
    try:
        mv = board.parse_san(text)
    except Exception:
        try:
            mv = board.parse_uci(text)
        except Exception:
            raise ValueError(f"could not parse as SAN or UCI: {text!r}")
    if not board.is_legal(mv):
        raise ValueError(f"illegal move: {text!r}")
    return mv

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", choices=["random", "heuristic"], default="heuristic")
    ap.add_argument("--you", choices=["white", "black"], default="white")
    ap.add_argument("--fen", default=None)
    args = ap.parse_args()

    board = chess.Board(args.fen) if args.fen else chess.Board()
    you_white = args.you == "white"

    def user_turn() -> bool:
        return (board.turn == chess.WHITE and you_white) or (board.turn == chess.BLACK and not you_white)

    print(f"Human vs bot | you={args.you} | mode={args.mode}")
    print("Enter SAN (e4, Nf3, O-O) or UCI (e2e4). Type 'quit' to exit.\n")

    while not board.is_game_over(claim_draw=True):
        print(board, "\n")

        if user_turn():
            raw = input("Your move: ").strip()
            if raw.lower() in ("q", "quit", "exit"):
                print("Bye.")
                return
            try:
                mv = parse_user_move(board, raw)
            except ValueError as e:
                print(e)
                continue
            board.push(mv)
        else:
            mv = random_legal_move(board) if args.mode == "random" else heuristic_1ply_move(board)
            san = board.san(mv)
            board.push(mv)
            print("Bot played:", san, f"({mv.uci()})\n")

    print(board)
    print("Game over:", board.result(claim_draw=True))

if __name__ == "__main__":
    main()
