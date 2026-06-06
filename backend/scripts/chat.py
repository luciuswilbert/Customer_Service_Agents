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

from tools.web_search import web_search
from tools.order_tracking import check_order_status

from agents.web_agent import get_agent as get_web_agent
from agents.order_tracking import get_agent as get_order_tracking_agent

if not os.environ.get("OPENAI_API_KEY"):
    print("Error: OPENAI_API_KEY environment variable not set.")
    sys.exit(1)

web_subagent = get_web_agent(tools=[web_search])
order_subagent = get_order_tracking_agent(tools=[check_order_status])

@tool
def call_web_subagent(query: str) -> str:
    """Call the web search subagent to find recent or current real-time information about news, events, and facts."""
    response = web_subagent.invoke({"messages": [HumanMessage(content=query)]})
    return response["messages"][-1].content

@tool
def call_order_subagent(query: str) -> str:
    """Call the order tracking subagent to look up order status and expected arrival by order ID."""
    response = order_subagent.invoke({"messages": [HumanMessage(content=query)]})
    return response["messages"][-1].content

main_agent = create_agent(
    model="gpt-4o",
    tools=[call_web_subagent, call_order_subagent],
    checkpointer=InMemorySaver(),
    system_prompt="You are a helpful Customer Service. You need to help the customers and call the tools to get proper data whenever needed. Always follow up the users at the end."
)

def authenticate_user(users_file: str = "../database/credentials.txt") -> bool:
    """Reads username/password from a CSV file and prompts the user to log in."""
    # Load credentials from file
    credentials = {}
    try:
        with open(users_file, newline="") as f:
            reader = csv.DictReader(f)
            for row in reader:
                credentials[row["username"].strip()] = row["password"].strip()
    except FileNotFoundError:
        print(f"Error: '{users_file}' not found.")
        return False

    # Allow up to 3 login attempts
    max_attempts = 3
    for attempt in range(1, max_attempts + 1):
        print(f"\n--- Login ({attempt}/{max_attempts}) ---")
        username = input("Username: ").strip()
        password = input("Password: ").strip()

        if credentials.get(username) == password:
            print(f"\nWelcome, {username}!")
            return True
        else:
            print("Invalid username or password.")

    print("Too many failed attempts. Exiting.")
    return False

def chat_loop():
    print("Type 'exit', 'quit', or use Ctrl+C to end the conversation.")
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
    if authenticate_user():
        chat_loop()
    else:
        sys.exit(1)
