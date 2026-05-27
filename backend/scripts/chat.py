import os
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

# 1. Import specific utility tools
from tools.web_search import web_search
from tools.math_tools import square_root, square
from tools.file_writer import write_to_txt

# 2. Import agent factory templates from the agents module
from agents.web_agent import get_agent as get_web_agent
from agents.math_agent import get_agent as get_math_agent
from agents.writer_agent import get_agent as get_writer_agent

# Verify API keys are set
if not os.environ.get("OPENAI_API_KEY"):
    print("Error: OPENAI_API_KEY environment variable not set.")
    sys.exit(1)

if not os.environ.get("TAVILY_API_KEY"):
    print("Warning: TAVILY_API_KEY not found. Web search tool might fail.")

# ==========================================
# Orchestration: Step A - Create Sub-Agents
# ==========================================
web_subagent = get_web_agent(tools=[web_search])
math_subagent = get_math_agent(tools=[square_root, square])
writer_subagent = get_writer_agent(tools=[write_to_txt])

# ==========================================
# Orchestration: Step B - Wrap Sub-Agents as Tools
# ==========================================
@tool
def call_web_subagent(query: str) -> str:
    """Call the web search subagent to find recent or current real-time information about news, events, and facts."""
    response = web_subagent.invoke({"messages": [HumanMessage(content=query)]})
    return response["messages"][-1].content

@tool
def call_math_subagent(instruction: str) -> str:
    """Call the mathematical subagent to calculate squares or square roots of numbers."""
    response = math_subagent.invoke({"messages": [HumanMessage(content=instruction)]})
    return response["messages"][-1].content

@tool
def call_writer_subagent(instruction: str) -> str:
    """Call the writer subagent to save or write research results, notes, or any generated text into a text (.txt) file."""
    response = writer_subagent.invoke({"messages": [HumanMessage(content=instruction)]})
    return response["messages"][-1].content

# ==========================================
# Orchestration: Step C - Build the Main Supervisor Agent
# ==========================================
main_agent = create_agent(
    model="gpt-4o",
    tools=[call_web_subagent, call_math_subagent, call_writer_subagent],
    checkpointer=InMemorySaver(),
    system_prompt="You are a helpful orchestrator assistant. You determine whether to handle questions yourself or call your specialized subagents (web, math, or writer) to complete complex tasks. Use the writer subagent whenever the user wants to write, save, or export content to a text file."
)

def chat_loop():
    print("--- Multi-Agent Supervisor Terminal Chat (Streaming) ---")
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
    chat_loop()

