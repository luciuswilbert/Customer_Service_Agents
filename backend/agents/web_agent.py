import sys
from pathlib import Path
from langchain.agents import create_agent
from langgraph.checkpoint.memory import InMemorySaver

# Resolve the backend root path
backend_root = Path(__file__).resolve().parent.parent

# Ensure backend root is in sys.path to allow sibling imports (like tools)
if str(backend_root) not in sys.path:
    sys.path.append(str(backend_root))

# System prompt instructions
system_prompt = "You are a helpful assistant. You can use the web search tool to find recent and up-to-date information."

def get_agent(tools):
    """
    Factory function to build the Agent with provided tools.
    """
    return create_agent(
        model="gpt-4o",
        tools=tools,
        checkpointer=InMemorySaver(),
        system_prompt=system_prompt
    )
