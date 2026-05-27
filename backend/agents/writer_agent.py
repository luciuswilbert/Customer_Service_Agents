import sys
from pathlib import Path
from langchain.agents import create_agent
from langgraph.checkpoint.memory import InMemorySaver

# Resolve the backend root path
backend_root = Path(__file__).resolve().parent.parent

# Ensure backend root is in sys.path to allow sibling imports (like tools)
if str(backend_root) not in sys.path:
    sys.path.append(str(backend_root))

# System prompt instructions for the writer agent
system_prompt = "You are a text writer subagent. Your main responsibility is to format and write provided text, information, or research notes into text files using your write_to_txt tool."

def get_agent(tools):
    """
    Factory function to build the Writer Agent with provided tools.
    """
    return create_agent(
        model="gpt-4o",
        tools=tools,
        checkpointer=InMemorySaver(),
        system_prompt=system_prompt
    )
