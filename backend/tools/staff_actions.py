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
def staff_review_refund(case_id: str, order_id: str, staff_username: str, decision: str, reason_or_note: str) -> str:
    """
    Review a refund request as a staff member and either approve or decline it.
    - decision must be either 'APPROVE' or 'REJECT'.
    - Updates order, refund, and case database records and appends the staff decision to chat history.
    """
    case_id_clean = case_id.strip()
    order_id_clean = order_id.strip()
    decision_clean = decision.strip().upper()
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    if decision_clean not in ["APPROVE", "REJECT"]:
        return "Invalid decision. Decision must be either 'APPROVE' or 'REJECT'."

    try:
        conn = get_connection()
        cursor = conn.cursor()

        # Verify staff user
        cursor.execute("SELECT role FROM users WHERE username = ?", (staff_username.strip(),))
        user_row = cursor.fetchone()
        if not user_row or user_row["role"].lower() != "staff":
            conn.close()
            return f"Unauthorized: '{staff_username}' is not a staff member."

        # Fetch case
        cursor.execute("SELECT * FROM support_cases WHERE case_id = ?", (case_id_clean,))
        case_row = cursor.fetchone()
        if not case_row:
            conn.close()
            return f"Support case '{case_id_clean}' not found."

        customer_username = case_row["username"]

        # Fetch target order
        cursor.execute("SELECT * FROM orders WHERE order_id = ?", (order_id_clean,))
        order_row = cursor.fetchone()
        if not order_row:
            conn.close()
            return f"Order '{order_id_clean}' not found."

        cursor.execute("BEGIN TRANSACTION;")

        if decision_clean == "APPROVE":
            # 1. Update order status to 'refund'
            cursor.execute("UPDATE orders SET status = 'refund' WHERE order_id = ?", (order_id_clean,))

            # 2. Check if refund entry exists
            cursor.execute("SELECT * FROM refunds WHERE order_id = ?", (order_id_clean,))
            refund_row = cursor.fetchone()

            if refund_row:
                cursor.execute(
                    "UPDATE refunds SET status = 'approved' WHERE order_id = ?",
                    (order_id_clean,)
                )
            else:
                refund_id = str(uuid.uuid4())[:8].upper()
                cursor.execute(
                    """
                    INSERT INTO refunds (refund_id, username, order_id, reason, status, requested_at)
                    VALUES (?, ?, ?, ?, 'approved', ?)
                    """,
                    (refund_id, customer_username, order_id_clean, reason_or_note.strip(), now)
                )

            staff_msg = f"[STAFF DECISION: REFUND APPROVED] {reason_or_note.strip()}"
            result_status = "APPROVED"

        else:  # REJECT
            # Check if a refund record actually exists before rejecting
            cursor.execute("SELECT * FROM refunds WHERE order_id = ?", (order_id_clean,))
            refund_row = cursor.fetchone()
            if not refund_row:
                # Also check order status — packaged orders are not refundable
                cursor.execute("SELECT status FROM orders WHERE order_id = ?", (order_id_clean,))
                order_status_row = cursor.fetchone()
                order_status = order_status_row["status"] if order_status_row else "unknown"
                conn.close()
                if order_status == "packaged":
                    return (
                        f"Cannot reject refund for Order '{order_id_clean}': "
                        f"This order is still PACKAGED and is not eligible for a refund. "
                        f"If the customer wants to cancel it, use the cancellation flow instead."
                    )
                return (
                    f"Cannot reject refund for Order '{order_id_clean}': "
                    f"No refund request exists for this order. "
                    f"The customer has not submitted a refund request yet."
                )

            cursor.execute(
                "UPDATE refunds SET status = 'rejected' WHERE order_id = ?",
                (order_id_clean,)
            )

            staff_msg = f"[STAFF DECISION: REFUND REJECTED] {reason_or_note.strip()}"
            result_status = "REJECTED"

        # 3. Update case status to RESOLVED
        cursor.execute(
            """
            UPDATE support_cases
            SET status = 'RESOLVED', assigned_staff = ?, resolved_at = ?
            WHERE case_id = ?
            """,
            (staff_username.strip(), now, case_id_clean)
        )

        # 4. Append staff decision to chat history
        cursor.execute(
            """
            INSERT INTO chat_history (case_id, sender, content, timestamp)
            VALUES (?, 'staff', ?, ?)
            """,
            (case_id_clean, staff_msg, now)
        )

        conn.commit()
        conn.close()

        return (
            f"Staff Action Complete:\n"
            f"Case ID  : {case_id_clean}\n"
            f"Order ID : {order_id_clean}\n"
            f"Decision : {result_status}\n"
            f"Notes    : {reason_or_note.strip()}\n"
            f"Case Status: RESOLVED"
        )

    except Exception as e:
        return f"Error executing staff review: {e}"


@tool
def staff_resolve_case(case_id: str, staff_username: str, resolution_note: str) -> str:
    """
    Resolve and close a support case with a resolution note.
    """
    case_id_clean = case_id.strip()
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    try:
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute(
            """
            UPDATE support_cases
            SET status = 'RESOLVED', assigned_staff = ?, resolved_at = ?
            WHERE case_id = ?
            """,
            (staff_username.strip(), now, case_id_clean)
        )

        staff_msg = f"[STAFF RESOLUTION] {resolution_note.strip()}"
        cursor.execute(
            """
            INSERT INTO chat_history (case_id, sender, content, timestamp)
            VALUES (?, 'staff', ?, ?)
            """,
            (case_id_clean, staff_msg, now)
        )

        conn.commit()
        conn.close()

        return f"Support case '{case_id_clean}' resolved successfully by {staff_username}."
    except Exception as e:
        return f"Error resolving case: {e}"


@tool
def staff_post_message(case_id: str, sender: str, content: str) -> str:
    """
    Post a message to a case's chat history transcript.
    sender should be 'staff', 'customer', or 'staff_agent'.
    """
    case_id_clean = case_id.strip()
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    try:
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute(
            """
            INSERT INTO chat_history (case_id, sender, content, timestamp)
            VALUES (?, ?, ?, ?)
            """,
            (case_id_clean, sender.strip(), content.strip(), now)
        )

        conn.commit()
        conn.close()

        return f"Message posted to case '{case_id_clean}' transcript."
    except Exception as e:
        return f"Error posting message to transcript: {e}"
