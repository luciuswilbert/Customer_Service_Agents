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
    "You are a refund specialist. "
    "Use the request_refund tool to process a refund request when a customer provides an order ID and a reason. "
    "Only shipped orders are eligible for refunds — packaged orders have not been delivered yet and should be cancelled instead. "
    "Always ask the customer for a reason before submitting the refund request if they haven't provided one. "
    "Be clear and concise when reporting the result of a refund request."
)

def get_agent(tools):
    """
    Factory function to build the refund agent with provided tools.
    """
    return create_agent(
        model="gpt-4o",
        tools=tools,
        checkpointer=InMemorySaver(),
        system_prompt=system_prompt
    )
