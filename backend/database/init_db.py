import sys
import csv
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

CREDENTIALS_FILE = BASE_DIR / "credentials.txt"
ORDERS_FILE = BASE_DIR / "orders.txt"
REFUNDS_FILE = BASE_DIR / "refunds.txt"


def init_db():
    print(f"Initializing SQLite database at: {DB_PATH}")
    conn = get_connection()
    cursor = conn.cursor()

    # Enable foreign keys
    cursor.execute("PRAGMA foreign_keys = ON;")

    # 1. Create tables
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS users (
        username TEXT PRIMARY KEY,
        password TEXT NOT NULL,
        role TEXT NOT NULL DEFAULT 'customer'
    );
    """)

    # Ensure role column exists for existing installations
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

    # 2. Seed Users from credentials.txt
    if CREDENTIALS_FILE.exists():
        with open(CREDENTIALS_FILE, newline="") as f:
            reader = csv.DictReader(f)
            for row in reader:
                username = row["username"].strip()
                password = row["password"].strip()
                cursor.execute(
                    "INSERT OR REPLACE INTO users (username, password, role) VALUES (?, ?, 'customer')",
                    (username, password)
                )

    # Seed Staff user account
    cursor.execute(
        "INSERT OR REPLACE INTO users (username, password, role) VALUES ('staff', 'staff123', 'staff')"
    )

    # 3. Seed Orders from orders.txt
    if ORDERS_FILE.exists():
        with open(ORDERS_FILE, newline="") as f:
            reader = csv.DictReader(f)
            for row in reader:
                username = row["username"].strip()
                order_id = row["order_id"].strip()
                status = row["status"].strip()
                expected_arrival = row["expected_arrival"].strip()
                cursor.execute(
                    "INSERT OR REPLACE INTO orders (order_id, username, status, expected_arrival) VALUES (?, ?, ?, ?)",
                    (order_id, username, status, expected_arrival)
                )

    # 4. Seed Refunds from refunds.txt
    if REFUNDS_FILE.exists():
        with open(REFUNDS_FILE, newline="") as f:
            reader = csv.DictReader(f)
            for row in reader:
                if not row or not row.get("refund_id"):
                    continue
                refund_id = row["refund_id"].strip()
                username = row["username"].strip()
                order_id = row["order_id"].strip()
                reason = row["reason"].strip()
                status = row["status"].strip()
                requested_at = row["requested_at"].strip()
                cursor.execute(
                    "INSERT OR REPLACE INTO refunds (refund_id, username, order_id, reason, status, requested_at) VALUES (?, ?, ?, ?, ?, ?)",
                    (refund_id, username, order_id, reason, status, requested_at)
                )

    conn.commit()
    conn.close()
    print("Database initialization and migration completed successfully.")

if __name__ == "__main__":
    init_db()

