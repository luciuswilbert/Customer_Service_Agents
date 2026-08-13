import sys
from pathlib import Path
from langchain.tools import tool

# Ensure backend root is in sys.path
backend_root = Path(__file__).resolve().parent.parent
if str(backend_root) not in sys.path:
    sys.path.append(str(backend_root))

from database.db import get_connection


@tool
def check_order_status(order_id: str, username: str) -> str:
    """Check the status and expected arrival of an order given its order ID and the logged-in username."""
    order_id_clean = order_id.strip()
    # Normalize padded leading zeros for lookup
    normalized_id = order_id_clean.lstrip("0") or "0"

    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM orders")
        rows = cursor.fetchall()
        conn.close()
    except Exception as e:
        return f"Error connecting to database: {e}"

    for row in rows:
        db_id = row["order_id"].strip()
        if db_id.lstrip("0") == normalized_id or db_id == order_id_clean:
            owner = row["username"].strip()
            if owner.lower() != username.strip().lower():
                return f"You do not have an order with ID: {order_id}."
            status = row["status"].strip()
            arrival = row["expected_arrival"].strip().replace("_", " ")
            return (
                f"Order ID: {db_id}\n"
                f"Owner: {owner}\n"
                f"Status: {status}\n"
                f"Expected Arrival: {arrival}"
            )

    return f"No order found with ID: {order_id}."

