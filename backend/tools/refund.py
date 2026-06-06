import csv
import uuid
from datetime import datetime
from pathlib import Path
from langchain.tools import tool


ORDERS_FILE = Path(__file__).resolve().parent.parent / "database" / "orders.txt"
REFUNDS_FILE = Path(__file__).resolve().parent.parent / "database" / "refunds.txt"


def _load_csv(filepath: Path) -> list[dict]:
    """Load all rows from a CSV file."""
    try:
        with open(filepath, newline="") as f:
            reader = csv.DictReader(f)
            return [row for row in reader]
    except FileNotFoundError:
        return []


def _save_csv(filepath: Path, rows: list[dict], fieldnames: list[str]) -> None:
    """Write all rows back to a CSV file."""
    with open(filepath, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


@tool
def request_refund(order_id: str, username: str, reason: str) -> str:
    """
    Request a refund for an order given its order ID, the logged-in username, and a reason.
    Only orders with status 'shipped' are eligible for a refund, as packaged orders
    have not been delivered yet and should be cancelled instead.
    On success, the order status is updated to 'refund' and the request is logged in refunds.txt.
    """
    orders = _load_csv(ORDERS_FILE)

    if not orders:
        return "Error: Could not load orders database. File not found."

    order_id_clean = order_id.strip().lstrip("0")
    order_fieldnames = list(orders[0].keys())

    target_order = None
    for order in orders:
        if order["order_id"].strip().lstrip("0") == order_id_clean:
            target_order = order
            break

    if not target_order:
        return f"No order found with ID: {order_id}."

    # Ownership check
    owner = target_order["username"].strip()
    if owner.lower() != username.strip().lower():
        return f"You do not have an order with ID: {order_id}."

    status = target_order["status"].strip().lower()

    # Status checks
    if status == "refund":
        return f"A refund has already been requested for Order ID {target_order['order_id'].strip()}."

    if status == "cancelled":
        return f"Order ID {target_order['order_id'].strip()} has been cancelled and is not eligible for a refund."

    if status == "packaged":
        return (
            f"Order ID {target_order['order_id'].strip()} is still packaged and has not been delivered yet. "
            "You can cancel this order instead of requesting a refund."
        )

    if status != "shipped":
        return (
            f"Order ID {target_order['order_id'].strip()} is not eligible for a refund. "
            f"Current status is '{status}'."
        )

    # Status is 'shipped' — proceed with refund
    # 1. Update order status to 'refund'
    target_order["status"] = "refund"
    _save_csv(ORDERS_FILE, orders, order_fieldnames)

    # 2. Log the refund request in refunds.txt
    refund_id = str(uuid.uuid4())[:8].upper()
    requested_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    refund_entry = {
        "refund_id": refund_id,
        "username": username.strip(),
        "order_id": target_order["order_id"].strip(),
        "reason": reason.strip(),
        "status": "pending",
        "requested_at": requested_at,
    }

    refund_fieldnames = ["refund_id", "username", "order_id", "reason", "status", "requested_at"]
    refunds = _load_csv(REFUNDS_FILE)
    refunds.append(refund_entry)
    _save_csv(REFUNDS_FILE, refunds, refund_fieldnames)

    return (
        f"Refund request submitted successfully.\n"
        f"Refund ID : {refund_id}\n"
        f"Order ID  : {target_order['order_id'].strip()}\n"
        f"Reason    : {reason.strip()}\n"
        f"Status    : Pending\n"
        f"Requested : {requested_at}"
    )
