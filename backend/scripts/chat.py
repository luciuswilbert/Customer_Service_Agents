import os
import csv
import sys
import uuid
from pathlib import Path
from dotenv import load_dotenv, find_dotenv

# Load .env file BEFORE other imports to make sure keys are available
load_dotenv(find_dotenv())

# Add backend to sys.path to allow importing custom components
backend_dir = Path(__file__).resolve().parent.parent
sys.path.append(str(backend_dir))

from langchain.tools import tool
from langchain.messages import HumanMessage
from langchain.agents import create_agent
from langgraph.checkpoint.memory import InMemorySaver

from tools.order_tracking import check_order_status
from tools.cancel_order import cancel_order
from tools.refund import request_refund
from tools.escalation import escalate_support_case
from tools.staff_actions import staff_review_refund, staff_resolve_case, staff_post_message

from agents.order_tracking import get_agent as get_order_tracking_agent
from agents.cancel_order import get_agent as get_cancel_order_agent
from agents.refund import get_agent as get_refund_agent
from agents.staff_copilot import get_agent as get_staff_copilot_agent

from database.db import get_connection

if not os.environ.get("OPENAI_API_KEY"):
    print("Error: OPENAI_API_KEY environment variable not set.")
    sys.exit(1)

order_subagent = get_order_tracking_agent(tools=[check_order_status])
cancel_subagent = get_cancel_order_agent(tools=[cancel_order])
refund_subagent = get_refund_agent(tools=[request_refund])

def build_customer_agent(username: str):
    @tool
    def order_tracking_subagent(query: str) -> str:
        """Call the order tracking subagent to look up order status and expected arrival by order ID."""
        response = order_subagent.invoke({"messages": [HumanMessage(content=f"{query} | logged_in_user: {username}")]})
        return response["messages"][-1].content

    @tool
    def cancel_order_subagent(query: str) -> str:
        """Call the cancel order subagent to cancel an order by order ID. Only packaged orders can be cancelled; shipped orders cannot."""
        response = cancel_subagent.invoke({"messages": [HumanMessage(content=f"{query} | logged_in_user: {username}")]})
        return response["messages"][-1].content

    @tool
    def refund_subagent_tool(query: str) -> str:
        """Call the refund subagent to request a refund for an order by order ID. Only shipped orders are eligible for refunds."""
        response = refund_subagent.invoke({"messages": [HumanMessage(content=f"{query} | logged_in_user: {username}")]})
        return response["messages"][-1].content

    @tool
    def escalate_tool(intent: str, summary: str, initial_message: str = "") -> str:
        """Call this tool when the customer wants to escalate an issue, speak to human support, or express strong complaint."""
        return escalate_support_case.invoke({
            "username": username,
            "intent": intent,
            "summary": summary,
            "initial_message": initial_message
        })

    return create_agent(
        model="gpt-4o",
        tools=[order_tracking_subagent, cancel_order_subagent, refund_subagent_tool, escalate_tool],
        checkpointer=InMemorySaver(),
        system_prompt=(
            f"You are a helpful customer service assistant. The currently logged-in user is '{username}'. "
            "When the user asks about an order, ask for the order ID if needed and call the order tracking subagent. "
            "When the user wants to cancel an order, call the cancel order subagent. "
            "When the user requests a refund, call the refund subagent. "
            "If the user asks for a human, expresses strong dissatisfaction, or has a complex issue, call `escalate_tool` to create a support case ticket."
        )
    )

def authenticate_user():
    """Returns tuple (username, role) on success, or (None, None) on failure."""
    max_attempts = 3
    for attempt in range(1, max_attempts + 1):
        print(f"\n--- Login ({attempt}/{max_attempts}) ---")
        username = input("Username: ").strip()
        password = input("Password: ").strip()

        try:
            conn = get_connection()
            cursor = conn.cursor()
            cursor.execute("SELECT username, password, role FROM users WHERE LOWER(username) = LOWER(?)", (username,))
            row = cursor.fetchone()
            conn.close()

            if row and row["password"] == password:
                db_username = row["username"]
                role = row["role"]
                print(f"\nWelcome, {db_username}! (Role: {role.upper()})")
                return db_username, role
            else:
                print("Invalid username or password.")
        except Exception as e:
            print(f"Database error during authentication: {e}")

    print("Too many failed attempts. Exiting.")
    return None, None


def display_escalated_cases():
    """Helper to display active escalated support cases for staff."""
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM support_cases ORDER BY created_at DESC")
        rows = cursor.fetchall()
        conn.close()

        print("\n--- ACTIVE SUPPORT CASES ---")
        if not rows:
            print("  (No active support cases found)")
        else:
            for r in rows:
                print(f"  📌 Case ID: {r['case_id']} | User: {r['username']} | Intent: {r['intent']} | Status: {r['status']}")
                print(f"     Summary: {r['summary']} | Created: {r['created_at']}")
        print("-" * 50)
    except Exception as e:
        print(f"Error fetching cases: {e}")


def customer_chat_loop(agent, username: str):
    print("\nHello! I'm your customer service assistant. Here's what I can help you with:")
    print("  📦  Track your order          - Ask: 'Where is my order?' or 'Track order 001'")
    print("  ❌  Cancel your order         - Ask: 'Cancel my order' or 'Cancel order 001'")
    print("  💰  Request a refund          - Ask: 'I want a refund for order 002'")
    print("  👨‍💼  Human Escalation        - Ask: 'I want to talk to human support'")
    print("\nType 'exit' or 'quit' to end the conversation.")
    print("-" * 50)
    
    config = {"configurable": {"thread_id": str(uuid.uuid4())}}
    
    while True:
        try:
            user_input = input("\nYou: ")
            if user_input.strip().lower() in ["exit", "quit"]:
                print("Goodbye!")
                break
            
            if not user_input.strip():
                continue
            
            print("\nAI: ", end="", flush=True)
            
            for chunk, metadata in agent.stream(
                {"messages": [HumanMessage(content=user_input)]},
                config=config,
                stream_mode="messages"
            ):
                if "AIMessage" in chunk.__class__.__name__ and chunk.content:
                    print(chunk.content, end="", flush=True)
                
            print()
            
        except KeyboardInterrupt:
            print("\nGoodbye!")
            break
        except Exception as e:
            print(f"\nError: {e}")


def staff_chat_loop(staff_username: str):
    display_escalated_cases()
    staff_agent = get_staff_copilot_agent(tools=[staff_review_refund, staff_resolve_case, staff_post_message])
    
    print("\n🛠️ STAFF AI CO-PILOT ASSISTANT READY.")
    print("Commands you can give to your AI Co-Pilot:")
    print("  ✅ Approve refund : 'Approve refund for order 002 under case CASE-XXXXXX'")
    print("  ❌ Reject refund  : 'Reject refund for order 001 under case CASE-XXXXXX because item was damaged by user'")
    print("  🔒 Resolve ticket : 'Close case CASE-XXXXXX with note: Issue solved'")
    print("  📋 View cases     : Type 'cases' to refresh list")
    print("\nType 'exit' or 'quit' to exit.")
    print("-" * 50)

    config = {"configurable": {"thread_id": str(uuid.uuid4())}}

    while True:
        try:
            user_input = input("\nStaff Co-Pilot > ")
            if user_input.strip().lower() in ["exit", "quit"]:
                print("Goodbye Staff!")
                break

            if user_input.strip().lower() == "cases":
                display_escalated_cases()
                continue

            if not user_input.strip():
                continue

            prompt = f"Staff user '{staff_username}': {user_input}"
            print("\nCo-Pilot Execution: ", end="", flush=True)

            for chunk, metadata in staff_agent.stream(
                {"messages": [HumanMessage(content=prompt)]},
                config=config,
                stream_mode="messages"
            ):
                if "AIMessage" in chunk.__class__.__name__ and chunk.content:
                    print(chunk.content, end="", flush=True)

            print()

        except KeyboardInterrupt:
            print("\nGoodbye Staff!")
            break
        except Exception as e:
            print(f"\nError: {e}")


if __name__ == "__main__":
    username, role = authenticate_user()
    if username:
        if role.lower() == "staff":
            staff_chat_loop(username)
        else:
            cust_agent = build_customer_agent(username)
            customer_chat_loop(cust_agent, username)
    else:
        sys.exit(1)

