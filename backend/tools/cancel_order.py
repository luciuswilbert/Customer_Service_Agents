import csv
from pathlib import Path
from langchain.tools import tool


ORDERS_FILE = Path(__file__).resolve().parent.parent / "database" / "orders.txt"


def _load_orders(filepath: Path) -> list[dict]:
    """Load all orders from the CSV file."""
    try:
        with open(filepath, newline="") as f:
            reader = csv.DictReader(f)
            return [row for row in reader]
    except FileNotFoundError:
        return []


def _save_orders(filepath: Path, orders: list[dict], fieldnames: list[str]) -> None:
    """Write all orders back to the CSV file."""
    with open(filepath, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(orders)


@tool
def cancel_order(order_id: str, username: str) -> str:
    """
    Cancel an order given its order ID and the logged-in username.
    An order can only be cancelled if its status is 'packaged'.
    Orders that have already been shipped cannot be cancelled.
    """
    orders = _load_orders(ORDERS_FILE)

    if not orders:
        return "Error: Could not load orders database. File not found."

    order_id_clean = order_id.strip().lstrip("0")
    fieldnames = list(orders[0].keys()) if orders else []

    for order in orders:
        if order["order_id"].strip().lstrip("0") == order_id_clean:
            owner = order["username"].strip()

            # Ownership check
            if owner.lower() != username.strip().lower():
                return f"You do not have an order with ID: {order_id}."

            status = order["status"].strip().lower()

            # Status checks
            if status == "cancelled":
                return f"Order ID {order['order_id'].strip()} has already been cancelled."

            if status == "shipped":
                return (
                    f"Order ID {order['order_id'].strip()} cannot be cancelled because it has already been shipped."
                )

            if status != "packaged":
                return (
                    f"Order ID {order['order_id'].strip()} cannot be cancelled. "
                    f"Current status is '{status}'. Only packaged orders can be cancelled."
                )

            # Status is 'packaged' — proceed with cancellation
            order["status"] = "cancelled"
            _save_orders(ORDERS_FILE, orders, fieldnames)
            return f"Order ID {order['order_id'].strip()} has been successfully cancelled."

    return f"No order found with ID: {order_id}."
