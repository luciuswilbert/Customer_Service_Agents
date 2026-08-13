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

from agents.order_tracking import get_agent as get_order_tracking_agent
from agents.cancel_order import get_agent as get_cancel_order_agent
from agents.refund import get_agent as get_refund_agent

if not os.environ.get("OPENAI_API_KEY"):
    print("Error: OPENAI_API_KEY environment variable not set.")
    sys.exit(1)

order_subagent = get_order_tracking_agent(tools=[check_order_status])
cancel_subagent = get_cancel_order_agent(tools=[cancel_order])
refund_subagent = get_refund_agent(tools=[request_refund])

def build_main_agent(username: str):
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

    return create_agent(
        model="gpt-4o",
        tools=[order_tracking_subagent, cancel_order_subagent, refund_subagent_tool],
        checkpointer=InMemorySaver(),
        system_prompt=(
            f"You are a helpful orchestrator assistant. The currently logged-in user is '{username}'. "
            "When the user asks about an order, ask them for the order ID if they haven't provided one, "
            "then call the order tracking subagent passing the order ID. "
            "When the user wants to cancel an order, ask them for the order ID if they haven't provided one, "
            "then call the cancel order subagent passing the order ID. "
            "When the user wants to request a refund, ask them for the order ID and reason if not provided, "
            "then call the refund subagent passing the order ID and reason. "
            "Always pass the logged-in username so ownership can be verified."
        )
    )

from database.db import get_connection

def authenticate_user():
    """Returns the logged-in username on success, or None on failure."""
    max_attempts = 3
    for attempt in range(1, max_attempts + 1):
        print(f"\n--- Login ({attempt}/{max_attempts}) ---")
        username = input("Username: ").strip()
        password = input("Password: ").strip()

        try:
            conn = get_connection()
            cursor = conn.cursor()
            cursor.execute("SELECT password FROM users WHERE LOWER(username) = LOWER(?)", (username,))
            row = cursor.fetchone()
            conn.close()

            if row and row["password"] == password:
                print(f"\nWelcome, {username}!")
                return username
            else:
                print("Invalid username or password.")
        except Exception as e:
            print(f"Database error during authentication: {e}")

    print("Too many failed attempts. Exiting.")
    return None


def chat_loop():
    print("\nHello! I'm your customer service assistant. Here's what I can help you with:")
    print("  📦  Track your order          - Ask: 'Where is my order?' or 'Track order 001'")
    print("  ❌  Cancel your order         - Ask: 'Cancel my order' or 'Cancel order 003'")
    print("  💰  Request a refund          - Ask: 'I want a refund' or 'Refund order 002'")
    print("\nType 'exit' or 'quit' to end the conversation.")
    print("-" * 30)
    
    # Configure unique thread id for this conversation session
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
            
            # Stream messages token-by-token from the MAIN orchestrator agent
            for chunk, metadata in main_agent.stream(
                {"messages": [HumanMessage(content=user_input)]},
                config=config,
                stream_mode="messages"
            ):
                # Filter and print conversational response text from the main agent
                if "AIMessage" in chunk.__class__.__name__ and chunk.content:
                    print(chunk.content, end="", flush=True)
                
            print() # Print final newline at end of the stream
            
        except KeyboardInterrupt:
            print("\nGoodbye!")
            break
        except Exception as e:
            print(f"\nError: {e}")

if __name__ == "__main__":
    username = authenticate_user()
    if username:
        main_agent = build_main_agent(username)
        chat_loop()
    else:
        sys.exit(1)
