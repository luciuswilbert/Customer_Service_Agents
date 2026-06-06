import sys
from pathlib import Path
from langchain.agents import create_agent
from langgraph.checkpoint.memory import InMemorySaver

# Resolve the backend root path
backend_root = Path(__file__).resolve().parent.parent

# Ensure backend root is in sys.path to allow sibling imports (like tools)
if str(backend_root) not in sys.path:
    sys.path.append(str(backend_root))

system_prompt = (
    "You are an order tracking specialist. "
    "Use the check_order_status tool to look up order details when a customer provides an order ID. "
    "Always be clear and concise when reporting order status and expected arrival."
)

def get_agent(tools):
    """
    Factory function to build the order tracking agent with provided tools.
    """
    return create_agent(
        model="gpt-4o",
        tools=tools,
        checkpointer=InMemorySaver(),
        system_prompt=system_prompt
    )
