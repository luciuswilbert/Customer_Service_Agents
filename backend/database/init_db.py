import sys
import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
backend_dir = BASE_DIR.parent
if str(backend_dir) not in sys.path:
    sys.path.append(str(backend_dir))
if str(BASE_DIR) not in sys.path:
    sys.path.append(str(BASE_DIR))

try:
    from database.db import DB_PATH, get_connection
except ModuleNotFoundError:
    from db import DB_PATH, get_connection


# ─────────────────────────────────────────────────────────────────────────────
# SEED DATA — Edit here to change demo users and orders
# ─────────────────────────────────────────────────────────────────────────────

SEED_USERS = [
    # (username, password, role)
    ("lucius",  "123",      "customer"),
    ("jesslyn", "123",      "customer"),
    ("staff",   "staff123", "staff"),
]

SEED_ORDERS = [
    # (order_id, username, status, expected_arrival)
    # lucius — 2 packaged (cancellable), 2 shipped (refundable)
    ("001", "lucius",  "packaged", "Est. 18 Aug 2026"),
    ("002", "lucius",  "shipped",  "Est. 15 Aug 2026"),
    ("003", "lucius",  "packaged", "Est. 21 Aug 2026"),
    ("004", "lucius",  "shipped",  "Est. 13 Aug 2026"),
    # jesslyn — 2 packaged (cancellable), 1 shipped (refundable)
    ("005", "jesslyn", "packaged", "Est. 17 Aug 2026"),
    ("006", "jesslyn", "shipped",  "Est. 14 Aug 2026"),
    ("007", "jesslyn", "packaged", "Est. 20 Aug 2026"),
]

# ─────────────────────────────────────────────────────────────────────────────


def init_db():
    print(f"Initializing SQLite database at: {DB_PATH}")
    conn = get_connection()
    cursor = conn.cursor()

    # Enable foreign keys
    cursor.execute("PRAGMA foreign_keys = ON;")

    # ── Create Tables ────────────────────────────────────────────────────────

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS users (
        username TEXT PRIMARY KEY,
        password TEXT NOT NULL,
        role TEXT NOT NULL DEFAULT 'customer'
    );
    """)

    # Migrate: add role column to existing installations if missing
    cursor.execute("PRAGMA table_info(users);")
    user_columns = [row["name"] for row in cursor.fetchall()]
    if "role" not in user_columns:
        cursor.execute("ALTER TABLE users ADD COLUMN role TEXT NOT NULL DEFAULT 'customer';")

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS orders (
        order_id TEXT PRIMARY KEY,
        username TEXT NOT NULL,
        status TEXT NOT NULL,
        expected_arrival TEXT NOT NULL,
        FOREIGN KEY (username) REFERENCES users (username) ON DELETE CASCADE
    );
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS refunds (
        refund_id TEXT PRIMARY KEY,
        username TEXT NOT NULL,
        order_id TEXT NOT NULL,
        reason TEXT NOT NULL,
        status TEXT NOT NULL,
        requested_at TEXT NOT NULL,
        FOREIGN KEY (username) REFERENCES users (username) ON DELETE CASCADE,
        FOREIGN KEY (order_id) REFERENCES orders (order_id) ON DELETE CASCADE
    );
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS support_cases (
        case_id TEXT PRIMARY KEY,
        username TEXT NOT NULL,
        intent TEXT NOT NULL,
        status TEXT NOT NULL DEFAULT 'OPEN',
        summary TEXT,
        assigned_staff TEXT,
        created_at TEXT NOT NULL,
        resolved_at TEXT,
        FOREIGN KEY (username) REFERENCES users (username) ON DELETE CASCADE
    );
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS chat_history (
        message_id INTEGER PRIMARY KEY AUTOINCREMENT,
        case_id TEXT NOT NULL,
        sender TEXT NOT NULL,
        content TEXT NOT NULL,
        timestamp TEXT NOT NULL,
        FOREIGN KEY (case_id) REFERENCES support_cases (case_id) ON DELETE CASCADE
    );
    """)

    conn.commit()

    # ── Wipe existing transactional data & re-seed ───────────────────────────
    cursor.execute("DELETE FROM refunds")
    cursor.execute("DELETE FROM chat_history")
    cursor.execute("DELETE FROM support_cases")
    cursor.execute("DELETE FROM orders")
    cursor.execute("DELETE FROM users")

    # Seed users
    cursor.executemany(
        "INSERT INTO users (username, password, role) VALUES (?, ?, ?)",
        SEED_USERS
    )

    # Seed orders
    cursor.executemany(
        "INSERT INTO orders (order_id, username, status, expected_arrival) VALUES (?, ?, ?, ?)",
        SEED_ORDERS
    )

    conn.commit()
    conn.close()
    print("Database initialization and seed completed successfully.")


if __name__ == "__main__":
    init_db()
