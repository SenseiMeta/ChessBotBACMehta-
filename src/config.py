"""Project paths and config."""
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent

DATA_DIR = PROJECT_ROOT / "data"
RAW_DIR = DATA_DIR / "raw"
PROCESSED_DIR = DATA_DIR / "processed"
REPORTS_DIR = PROJECT_ROOT / "reports"
PLAYED_GAMES_DIR = REPORTS_DIR / "played_games"

GAMES_CSV = RAW_DIR / "games.csv"
DOWNLOADS_GAMES_CSV = Path.home() / "Downloads" / "games.csv"

GAMES_CLEAN_PATH = PROCESSED_DIR / "games_clean.parquet"

EXAMPLES_ALL = PROCESSED_DIR / "examples_all.parquet"
EXAMPLES_TRAIN = PROCESSED_DIR / "examples_train.parquet"
EXAMPLES_VAL = PROCESSED_DIR / "examples_val.parquet"
EXAMPLES_TEST = PROCESSED_DIR / "examples_test.parquet"

MOVE_VOCAB_PATH = PROCESSED_DIR / "move_vocab.json"
POLICY_MODEL_PATH = REPORTS_DIR / "policy.pt"
POLICY_META_PATH = REPORTS_DIR / "policy_meta.json"
