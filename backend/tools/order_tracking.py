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


@tool
def check_order_status(order_id: str, username: str) -> str:
    """Check the status and expected arrival of an order given its order ID and the logged-in username."""
    orders = _load_orders(ORDERS_FILE)

    if not orders:
        return "Error: Could not load orders database. File not found."

    order_id_clean = order_id.strip().lstrip("0")

    for order in orders:
        if order["order_id"].strip().lstrip("0") == order_id_clean:
            owner = order["username"].strip()
            if owner.lower() != username.strip().lower():
                return f"You do not have an order with ID: {order_id}."
            status = order["status"].strip()
            arrival = order["expected_arrival"].strip().replace("_", " ")
            return (
                f"Order ID: {order['order_id'].strip()}\n"
                f"Owner: {owner}\n"
                f"Status: {status}\n"
                f"Expected Arrival: {arrival}"
            )

    return f"No order found with ID: {order_id}."
