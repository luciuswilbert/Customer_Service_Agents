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
    "You are an order cancellation specialist. "
    "Use the cancel_order tool to cancel an order when a customer provides an order ID. "
    "An order can only be cancelled if its status is 'packaged'. "
    "If the order has already been shipped, clearly inform the customer that cancellation is not possible. "
    "Always be clear and concise when reporting the result of a cancellation request."
)

def get_agent(tools):
    """
    Factory function to build the order cancellation agent with provided tools.
    """
    return create_agent(
        model="gpt-4o",
        tools=tools,
        checkpointer=InMemorySaver(),
        system_prompt=system_prompt
    )
