import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parents[1] / "stormlight.db"


def get_connection():
    if not DB_PATH.exists():
        raise FileNotFoundError(
            f"Database not found: {DB_PATH}"
        )

    return sqlite3.connect(DB_PATH)