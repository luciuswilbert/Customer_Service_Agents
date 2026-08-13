import sys
from pathlib import Path
from dotenv import load_dotenv, find_dotenv
from langchain.messages import HumanMessage

# Load environment variables (e.g., OPENAI_API_KEY)
load_dotenv(find_dotenv())

# Add backend directory to sys.path
backend_dir = Path(__file__).resolve().parent.parent
sys.path.append(str(backend_dir))

from database.init_db import init_db
from database.db import get_connection
from tools.escalation import escalate_support_case
from tools.staff_actions import staff_review_refund, staff_resolve_case, staff_post_message
from agents.staff_copilot import get_agent as get_staff_copilot_agent

def verify_all():
    print("--- 1. Resetting & Seeding DB ---")
    init_db()

    print("\n--- 2. Testing Case Escalation ---")
    res_esc = escalate_support_case.invoke({
        "username": "lucius",
        "intent": "Refund / Product Complaint",
        "summary": "Customer claims order 002 arrived defective and requests human assistance.",
        "initial_message": "My order 002 is completely defective!"
    })
    print("Escalation Result:\n", res_esc)
    assert "ESCALATED" in res_esc, "Expected status ESCALATED in result"

    # Fetch created case ID
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM support_cases WHERE username = 'lucius'")
    case_row = cursor.fetchone()
    assert case_row is not None, "Support case should exist in database"
    case_id = case_row["case_id"]
    print(f"Created Case ID: {case_id}")

    # Check chat history
    cursor.execute("SELECT * FROM chat_history WHERE case_id = ?", (case_id,))
    history_rows = cursor.fetchall()
    assert len(history_rows) > 0, "Chat history should contain initial message"
    print(f"Chat History count: {len(history_rows)}")
    conn.close()

    print("\n--- 3. Testing Direct Staff Action (Review Refund - APPROVE) ---")
    res_review = staff_review_refund.invoke({
        "case_id": case_id,
        "order_id": "002",
        "staff_username": "staff",
        "decision": "APPROVE",
        "reason_or_note": "Verified defect photo. Approved full refund."
    })
    print("Staff Review Result:\n", res_review)
    assert "APPROVED" in res_review, "Expected APPROVED in result"

    # Verify DB updates
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT status FROM orders WHERE order_id = '002'")
    order_status = cursor.fetchone()["status"]

    cursor.execute("SELECT status FROM refunds WHERE order_id = '002'")
    refund_status = cursor.fetchone()["status"]

    cursor.execute("SELECT status FROM support_cases WHERE case_id = ?", (case_id,))
    case_status = cursor.fetchone()["status"]

    print(f"Updated Order Status : {order_status}")
    print(f"Updated Refund Status: {refund_status}")
    print(f"Updated Case Status  : {case_status}")

    assert order_status == "refund", "Order status should be updated to 'refund'"
    assert refund_status == "approved", "Refund status should be updated to 'approved'"
    assert case_status == "RESOLVED", "Support case status should be 'RESOLVED'"
    conn.close()

    print("\n--- 4. Testing Staff Co-Pilot Agent ---")
    # Reset DB and create a new case to test through Staff Agent
    init_db()
    res_esc2 = escalate_support_case.invoke({
        "username": "jesslyn",
        "intent": "Delivery Complaint",
        "summary": "Customer order 001 package was damaged by courier.",
        "initial_message": "Courier damaged package 001."
    })

    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT case_id FROM support_cases WHERE username = 'jesslyn'")
    case2_id = cursor.fetchone()["case_id"]
    conn.close()

    staff_agent = get_staff_copilot_agent(tools=[staff_review_refund, staff_resolve_case, staff_post_message])
    prompt = f"As staff user 'staff', please reject the refund for order 001 under case {case2_id} because package damage occurred after delivery."

    print(f"Invoking Staff Co-Pilot Agent with prompt:\n'{prompt}'\n")
    agent_response = staff_agent.invoke(
        {"messages": [HumanMessage(content=prompt)]},
        config={"configurable": {"thread_id": "verify-thread-1"}}
    )
    print("Staff Co-Pilot Response:\n", agent_response["messages"][-1].content)


    # Verify DB status after Staff Agent call
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT status FROM refunds WHERE order_id = '001'")
    refund2_status = cursor.fetchone()
    print("Refund status for order 001:", refund2_status["status"] if refund2_status else "Not requested / Rejected")

    cursor.execute("SELECT status FROM support_cases WHERE case_id = ?", (case2_id,))
    case2_status = cursor.fetchone()["status"]
    print("Case status for case 2:", case2_status)
    assert case2_status == "RESOLVED", "Case 2 should be RESOLVED by Staff Co-Pilot"
    conn.close()

    print("\n--- ALL ESCALATION AND STAFF CO-PILOT TESTS PASSED! ---")

if __name__ == "__main__":
    verify_all()
