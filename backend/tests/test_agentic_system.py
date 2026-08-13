import sys
import pytest
from pathlib import Path
from dotenv import load_dotenv, find_dotenv
from langchain.messages import HumanMessage

# Ensure backend root is in sys.path
backend_dir = Path(__file__).resolve().parent.parent
if str(backend_dir) not in sys.path:
    sys.path.append(str(backend_dir))

load_dotenv(find_dotenv())

from database.init_db import init_db
from database.db import get_connection
from tools.order_tracking import check_order_status
from tools.cancel_order import cancel_order
from tools.refund import request_refund
from tools.escalation import escalate_support_case
from tools.staff_actions import staff_review_refund, staff_resolve_case, staff_post_message
from agents.staff_copilot import get_agent as get_staff_copilot_agent

@pytest.fixture(autouse=True)
def setup_database():
    """Reset and seed the SQLite database before every test."""
    init_db()

def test_check_order_status_valid_owner():
    """Verify order lookup succeeds for authorized owner."""
    res = check_order_status.invoke({"order_id": "001", "username": "lucius"})
    assert "packaged" in res.lower()
    assert "001" in res

def test_check_order_status_unauthorized():
    """Verify order lookup fails for unauthorized customer."""
    res = check_order_status.invoke({"order_id": "001", "username": "jesslyn"})
    assert "do not have an order" in res.lower()

def test_cancel_order_packaged_status_mutation():
    """Verify cancelling a packaged order mutates SQLite database state to 'cancelled'."""
    res = cancel_order.invoke({"order_id": "001", "username": "lucius"})
    assert "successfully cancelled" in res.lower()

    # Query DB to assert state change
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT status FROM orders WHERE order_id = '001'")
    status = cursor.fetchone()["status"]
    conn.close()
    assert status == "cancelled"

def test_cancel_order_shipped_rejection():
    """Verify shipped orders cannot be cancelled."""
    res = cancel_order.invoke({"order_id": "002", "username": "jesslyn"})
    assert "cannot be cancelled because it has already been shipped" in res.lower()

def test_request_refund_atomic_transaction():
    """Verify requesting refund for shipped order updates order status and creates refund record."""
    res = request_refund.invoke({"order_id": "002", "username": "jesslyn", "reason": "Defective product"})
    assert "submitted successfully" in res.lower()

    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT status FROM orders WHERE order_id = '002'")
    order_status = cursor.fetchone()["status"]

    cursor.execute("SELECT * FROM refunds WHERE order_id = '002'")
    refund_row = cursor.fetchone()
    conn.close()

    assert order_status == "refund"
    assert refund_row is not None
    assert refund_row["status"] == "pending"

def test_escalate_support_case_creation():
    """Verify human support escalation creates support case and logs transcript."""
    res = escalate_support_case.invoke({
        "username": "lucius",
        "intent": "Defective Item Complaint",
        "summary": "Customer order 001 arrived damaged.",
        "initial_message": "My order 001 arrived completely broken!"
    })
    assert "ESCALATED" in res

    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM support_cases WHERE username = 'lucius'")
    case_row = cursor.fetchone()
    assert case_row is not None
    case_id = case_row["case_id"]

    cursor.execute("SELECT * FROM chat_history WHERE case_id = ?", (case_id,))
    history = cursor.fetchall()
    conn.close()

    assert len(history) > 0
    assert "broken" in history[0]["content"]

def test_staff_review_refund_approval():
    """Verify staff approving a refund updates order, refund, and case status in DB."""
    # First request a refund to set up state
    request_refund.invoke({"order_id": "002", "username": "jesslyn", "reason": "Defective"})
    
    # Create support case
    escalate_support_case.invoke({
        "username": "jesslyn",
        "intent": "Refund Request",
        "summary": "Request refund order 002",
        "initial_message": "Please refund order 002"
    })

    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT case_id FROM support_cases WHERE username = 'jesslyn'")
    case_id = cursor.fetchone()["case_id"]
    conn.close()

    # Staff approves refund
    res = staff_review_refund.invoke({
        "case_id": case_id,
        "order_id": "002",
        "staff_username": "staff",
        "decision": "APPROVE",
        "reason_or_note": "Defect confirmed via photo."
    })
    assert "APPROVED" in res

    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT status FROM orders WHERE order_id = '002'")
    assert cursor.fetchone()["status"] == "refund"

    cursor.execute("SELECT status FROM refunds WHERE order_id = '002'")
    assert cursor.fetchone()["status"] == "approved"

    cursor.execute("SELECT status FROM support_cases WHERE case_id = ?", (case_id,))
    assert cursor.fetchone()["status"] == "RESOLVED"
    conn.close()

def test_staff_copilot_agent_trajectory():
    """Verify Staff AI Co-Pilot agent interprets natural language and invokes tools correctly."""
    # Request refund for 002
    request_refund.invoke({"order_id": "002", "username": "jesslyn", "reason": "Item broken"})
    
    # Create support case
    escalate_support_case.invoke({
        "username": "jesslyn",
        "intent": "Refund Request",
        "summary": "Order 002 broken",
        "initial_message": "Need refund for order 002"
    })

    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT case_id FROM support_cases WHERE username = 'jesslyn'")
    case_id = cursor.fetchone()["case_id"]
    conn.close()

    staff_agent = get_staff_copilot_agent(tools=[staff_review_refund, staff_resolve_case, staff_post_message])
    prompt = f"As staff user 'staff', please approve the refund for order 002 under case {case_id} because defect was confirmed."

    response = staff_agent.invoke(
        {"messages": [HumanMessage(content=prompt)]},
        config={"configurable": {"thread_id": "pytest-thread-1"}}
    )
    
    assert len(response["messages"]) > 1

    # Assert SQLite database state changed via staff agent action
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT status FROM refunds WHERE order_id = '002'")
    assert cursor.fetchone()["status"] == "approved"

    cursor.execute("SELECT status FROM support_cases WHERE case_id = ?", (case_id,))
    assert cursor.fetchone()["status"] == "RESOLVED"
    conn.close()
