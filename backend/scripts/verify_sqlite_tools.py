import sys
from pathlib import Path

# Add backend directory to sys.path
backend_dir = Path(__file__).resolve().parent.parent
sys.path.append(str(backend_dir))

from database.init_db import init_db
from tools.order_tracking import check_order_status
from tools.cancel_order import cancel_order
from tools.refund import request_refund

def test_all():
    print("--- 1. Initializing & Seeding DB ---")
    init_db()

    print("\n--- 2. Testing check_order_status ---")
    res1 = check_order_status.invoke({"order_id": "001", "username": "lucius"})
    print("Check 001 (lucius):", res1)
    assert "packaged" in res1.lower(), "Expected order 001 to be packaged"

    res_unauth = check_order_status.invoke({"order_id": "001", "username": "jesslyn"})
    print("Check 001 (jesslyn - unauthorized):", res_unauth)
    assert "do not have an order" in res_unauth.lower(), "Expected unauthorized error"

    print("\n--- 3. Testing cancel_order ---")
    res_cancel = cancel_order.invoke({"order_id": "001", "username": "lucius"})
    print("Cancel 001 (lucius):", res_cancel)
    assert "successfully cancelled" in res_cancel.lower(), "Expected successful cancellation"

    # Verify status changed in DB
    res1_updated = check_order_status.invoke({"order_id": "001", "username": "lucius"})
    print("Check 001 after cancel:", res1_updated)
    assert "cancelled" in res1_updated.lower(), "Expected status to be cancelled"

    print("\n--- 4. Testing request_refund ---")
    res_refund = request_refund.invoke({"order_id": "002", "username": "jesslyn", "reason": "Defective item"})
    print("Refund 002 (jesslyn):", res_refund)
    assert "submitted successfully" in res_refund.lower(), "Expected refund submission success"

    res2_updated = check_order_status.invoke({"order_id": "002", "username": "jesslyn"})
    print("Check 002 after refund:", res2_updated)
    assert "refund" in res2_updated.lower(), "Expected status to be refund"

    print("\n--- ALL SQLITE TOOL TESTS PASSED! ---")

if __name__ == "__main__":
    test_all()
