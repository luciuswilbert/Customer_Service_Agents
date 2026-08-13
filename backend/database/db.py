import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent / "customer_service.db"

def get_connection(db_path: Path = DB_PATH) -> sqlite3.Connection:
    """Returns a SQLite database connection with row factory configured to Row dict-like objects."""
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    return conn
