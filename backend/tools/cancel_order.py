import sys
from pathlib import Path
from langchain.tools import tool

# Ensure backend root is in sys.path
backend_root = Path(__file__).resolve().parent.parent
if str(backend_root) not in sys.path:
    sys.path.append(str(backend_root))

from database.db import get_connection


@tool
def cancel_order(order_id: str, username: str) -> str:
    """
    Cancel an order given its order ID and the logged-in username.
    An order can only be cancelled if its status is 'packaged'.
    Orders that have already been shipped cannot be cancelled.
    """
    order_id_clean = order_id.strip()
    normalized_id = order_id_clean.lstrip("0") or "0"

    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM orders")
        rows = cursor.fetchall()
    except Exception as e:
        return f"Error connecting to database: {e}"

    target_order = None
    for row in rows:
        db_id = row["order_id"].strip()
        if db_id.lstrip("0") == normalized_id or db_id == order_id_clean:
            target_order = row
            break

    if not target_order:
        conn.close()
        return f"No order found with ID: {order_id}."

    owner = target_order["username"].strip()
    actual_order_id = target_order["order_id"].strip()

    # Ownership check
    if owner.lower() != username.strip().lower():
        conn.close()
        return f"You do not have an order with ID: {order_id}."

    status = target_order["status"].strip().lower()

    # Status checks
    if status == "cancelled":
        conn.close()
        return f"Order ID {actual_order_id} has already been cancelled."

    if status == "shipped":
        conn.close()
        return f"Order ID {actual_order_id} cannot be cancelled because it has already been shipped."

    if status != "packaged":
        conn.close()
        return (
            f"Order ID {actual_order_id} cannot be cancelled. "
            f"Current status is '{status}'. Only packaged orders can be cancelled."
        )

    # Status is 'packaged' — proceed with cancellation
    try:
        cursor.execute("UPDATE orders SET status = 'cancelled' WHERE order_id = ?", (actual_order_id,))
        conn.commit()
        conn.close()
        return f"Order ID {actual_order_id} has been successfully cancelled."
    except Exception as e:
        conn.close()
        return f"Error updating order status: {e}"

