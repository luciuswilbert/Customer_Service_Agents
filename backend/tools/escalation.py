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
def escalate_support_case(username: str, intent: str, summary: str, initial_message: str = "") -> str:
    """
    Escalate an unresolved issue or complaint to human support.
    Requires sufficient details (Order ID and clear description of the issue) in summary or initial_message.
    """
    msg_content = initial_message.strip() if initial_message.strip() else summary.strip()

    # Information completeness check
    if len(msg_content) < 15 or msg_content.lower() in ["user requested human", "human support", "talk to human", "escalate"]:
        return (
            "INSUFFICIENT_INFORMATION: Before I escalate your ticket to human support, please provide your Order ID "
            "and a clear description of the issue so our staff team has enough information to assist you."
        )

    case_num = str(uuid.uuid4())[:6].upper()
    case_id = f"CASE-{case_num}"
    created_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    try:
        conn = get_connection()
        cursor = conn.cursor()

        # 1. Create support case
        cursor.execute(
            """
            INSERT INTO support_cases (case_id, username, intent, status, summary, created_at)
            VALUES (?, ?, ?, 'ESCALATED', ?, ?)
            """,
            (case_id, username.strip(), intent.strip(), summary.strip(), created_at)
        )

        # 2. Log initial message to chat history
        cursor.execute(
            """
            INSERT INTO chat_history (case_id, sender, content, timestamp)
            VALUES (?, 'customer', ?, ?)
            """,
            (case_id, msg_content, created_at)
        )

        conn.commit()
        conn.close()

        return (
            f"Your case has been successfully escalated to human support.\n"
            f"Case ID : {case_id}\n"
            f"Intent  : {intent.strip()}\n"
            f"Status  : ESCALATED (Awaiting Staff Review)\n"
            f"A support staff agent will review your chat transcript shortly."
        )

    except Exception as e:
        return f"Error escalating support case: {e}"

