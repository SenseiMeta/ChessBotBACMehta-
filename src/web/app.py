from __future__ import annotations

import uuid
from pathlib import Path
from typing import Optional, Literal

import chess
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

# Paths
HERE = Path(__file__).resolve().parent
STATIC_DIR = HERE / "static"
INDEX_HTML = STATIC_DIR / "index.html"

app = FastAPI()

# Allow local dev frontends too (safe for dev)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Serve /static/*
app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")


@app.get("/")
def root():
    if not INDEX_HTML.exists():
        raise HTTPException(status_code=500, detail=f"Missing {INDEX_HTML}")
    return FileResponse(str(INDEX_HTML))


# -------------------------
# Simple in-memory game store
# -------------------------
Mode = Literal["random", "heuristic", "ml"]
Color = Literal["white", "black"]

GAMES: dict[str, dict] = {}


class NewGameReq(BaseModel):
    mode: Mode = "heuristic"
    you: Color = "white"
    fen: Optional[str] = None


class MoveReq(BaseModel):
    game_id: str
    move: str  # SAN or UCI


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


def game_status(board: chess.Board) -> str:
    if board.is_checkmate():
        return "Checkmate"
    if board.is_stalemate():
        return "Stalemate"
    if board.is_insufficient_material():
        return "Draw (insufficient material)"
    if board.can_claim_fifty_moves():
        return "Draw claimable (50-move rule)"
    if board.can_claim_threefold_repetition():
        return "Draw claimable (threefold repetition)"
    if board.is_check():
        return "Check"
    return "In progress"


def get_bot_move(board: chess.Board, mode: str) -> chess.Move:
    from src.chess.baselines import random_legal_move, heuristic_1ply_move

    if mode == "random":
        return random_legal_move(board)
    if mode == "heuristic":
        return heuristic_1ply_move(board)

    # ML mode (only if trained artifacts exist)
    try:
        import json
        import torch
        from src.config import MOVE_VOCAB_PATH, POLICY_META_PATH, POLICY_MODEL_PATH
        from src.chess.model import PolicyCNN
        from src.chess.move_encoding import build_or_load_vocab
        from src.chess.policy_bot import select_policy_move

        if not POLICY_MODEL_PATH.exists() or not MOVE_VOCAB_PATH.exists() or not POLICY_META_PATH.exists():
            return heuristic_1ply_move(board)

        with open(POLICY_META_PATH) as f:
            meta = json.load(f)

        move_to_idx, idx_to_move = build_or_load_vocab()
        model = PolicyCNN(in_planes=meta["in_planes"], num_moves=meta["num_moves"])
        model.load_state_dict(torch.load(POLICY_MODEL_PATH, map_location="cpu", weights_only=True))
        model.eval()

        return select_policy_move(board, model, move_to_idx, idx_to_move, topk=50)
    except Exception:
        return heuristic_1ply_move(board)


@app.post("/new_game")
def new_game(req: NewGameReq):
    board = chess.Board(req.fen) if req.fen else chess.Board()

    game_id = str(uuid.uuid4())
    GAMES[game_id] = {
        "mode": req.mode,
        "you": req.you,
        "board_fen": board.fen(),
        "moves": [],
    }

    # If user chose black, bot plays first
    if req.you == "black" and not board.is_game_over(claim_draw=True):
        mv_bot = get_bot_move(board, req.mode)
        bot_san = board.san(mv_bot)
        board.push(mv_bot)
        GAMES[game_id]["board_fen"] = board.fen()
        GAMES[game_id]["moves"].append({"uci": mv_bot.uci(), "san": bot_san})

    return {
        "game_id": game_id,
        "fen": GAMES[game_id]["board_fen"],
        "moves": GAMES[game_id]["moves"],
        "status": game_status(chess.Board(GAMES[game_id]["board_fen"])),
    }


@app.get("/state/{game_id}")
def state(game_id: str):
    g = GAMES.get(game_id)
    if not g:
        raise HTTPException(status_code=404, detail="unknown game_id")
    return {"game_id": game_id, "fen": g["board_fen"], "moves": g["moves"], "mode": g["mode"], "you": g["you"]}


@app.post("/move")
def move(req: MoveReq):
    g = GAMES.get(req.game_id)
    if not g:
        raise HTTPException(status_code=404, detail="unknown game_id")

    board = chess.Board(g["board_fen"])
    try:
        mv = parse_user_move(board, req.move)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    user_san = board.san(mv)
    board.push(mv)
    g["moves"].append({"uci": mv.uci(), "san": user_san})

    # if game ended after user move
    if board.is_game_over(claim_draw=True):
        g["board_fen"] = board.fen()
        return {
            "fen": board.fen(),
            "status": game_status(board),
            "result": board.result(claim_draw=True),
            "bot_move_san": None,
            "bot_move_uci": None,
        }

    # bot move
    mv_bot = get_bot_move(board, g["mode"])
    bot_san = board.san(mv_bot)
    board.push(mv_bot)
    g["moves"].append({"uci": mv_bot.uci(), "san": bot_san})

    g["board_fen"] = board.fen()

    out = {
        "fen": board.fen(),
        "status": game_status(board),
        "bot_move_san": bot_san,
        "bot_move_uci": mv_bot.uci(),
    }
    if board.is_game_over(claim_draw=True):
        out["result"] = board.result(claim_draw=True)
    return out
