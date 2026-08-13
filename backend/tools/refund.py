import sys
import uuid
from datetime import datetime
from pathlib import Path
from langchain.tools import tool

# Ensure backend root is in sys.path
backend_root = Path(__file__).resolve().parent.parent
if str(backend_root) not in sys.path:
    sys.path.append(str(backend_root))

from database.db import get_connection


@tool
def request_refund(order_id: str, username: str, reason: str) -> str:
    """
    Request a refund for an order given its order ID, the logged-in username, and a reason.
    Only orders with status 'shipped' are eligible for a refund, as packaged orders
    have not been delivered yet and should be cancelled instead.
    On success, the order status is updated to 'refund' and the request is logged in SQLite database.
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

    actual_order_id = target_order["order_id"].strip()

    # Ownership check
    owner = target_order["username"].strip()
    if owner.lower() != username.strip().lower():
        conn.close()
        return f"You do not have an order with ID: {order_id}."

    status = target_order["status"].strip().lower()

    # Status checks
    if status == "refund":
        conn.close()
        return f"A refund has already been requested for Order ID {actual_order_id}."

    if status == "cancelled":
        conn.close()
        return f"Order ID {actual_order_id} has been cancelled and is not eligible for a refund."

    if status == "packaged":
        conn.close()
        return (
            f"Order ID {actual_order_id} is still packaged and has not been delivered yet. "
            "You can cancel this order instead of requesting a refund."
        )

    if status != "shipped":
        conn.close()
        return (
            f"Order ID {actual_order_id} is not eligible for a refund. "
            f"Current status is '{status}'."
        )

    # Status is 'shipped' — proceed with refund
    refund_id = str(uuid.uuid4())[:8].upper()
    requested_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    try:
        cursor.execute("BEGIN TRANSACTION;")
        # 1. Update order status to 'refund'
        cursor.execute("UPDATE orders SET status = 'refund' WHERE order_id = ?", (actual_order_id,))
        # 2. Insert into refunds table
        cursor.execute(
            """
            INSERT INTO refunds (refund_id, username, order_id, reason, status, requested_at)
            VALUES (?, ?, ?, ?, 'pending', ?)
            """,
            (refund_id, username.strip(), actual_order_id, reason.strip(), requested_at)
        )
        conn.commit()
        conn.close()

        return (
            f"Refund request submitted successfully.\n"
            f"Refund ID : {refund_id}\n"
            f"Order ID  : {actual_order_id}\n"
            f"Reason    : {reason.strip()}\n"
            f"Status    : Pending\n"
            f"Requested : {requested_at}"
        )
    except Exception as e:
        conn.rollback()
        conn.close()
        return f"Error executing refund transaction: {e}"

