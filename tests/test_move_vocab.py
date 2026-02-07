"""
Test move vocab: build from small synthetic df, check encode/decode.
"""
import json
import sys
import tempfile
from pathlib import Path

import pandas as pd

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT))

from src.chess.move_encoding import build_vocab_from_series, encode_move, decode_idx


def test_build_vocab_encode_decode():
    df = pd.DataFrame({"target_move_uci": ["e2e4", "e7e5", "e2e4", "g1f3", "e7e5"]})
    with tempfile.TemporaryDirectory() as d:
        path = Path(d) / "vocab.json"
        move_to_idx, idx_to_move = build_vocab_from_series(df["target_move_uci"], path)
        assert path.exists()
        vocab_list = json.load(open(path))
        assert set(vocab_list) == {"e2e4", "e7e5", "g1f3"}
        assert encode_move("e2e4", move_to_idx) >= 0
        assert encode_move("unknown", move_to_idx) == -1
        uci = decode_idx(0, idx_to_move)
        assert uci in vocab_list
        assert decode_idx(encode_move("g1f3", move_to_idx), idx_to_move) == "g1f3"
