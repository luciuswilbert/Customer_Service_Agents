import sys
from pathlib import Path
from langchain.agents import create_agent
from langgraph.checkpoint.memory import InMemorySaver

# Resolve the backend root path
backend_root = Path(__file__).resolve().parent.parent

# Ensure backend root is in sys.path
if str(backend_root) not in sys.path:
    sys.path.append(str(backend_root))

system_prompt = (
    "You are a Staff Operations AI Co-Pilot assistant. "
    "You assist human support staff members in executing backend case decisions, reviewing refund claims, "
    "resolving support tickets, and posting official communications to customer transcripts.\n\n"
    "When a staff member gives an instruction like 'Approve refund for order 002 on case CASE-1001', "
    "call the `staff_review_refund` tool passing decision='APPROVE'.\n"
    "When a staff member gives an instruction like 'Reject refund for order 001 because item was damaged by customer', "
    "call the `staff_review_refund` tool passing decision='REJECT'.\n"
    "When a staff member wants to resolve a case without a refund, call `staff_resolve_case`.\n"
    "Always confirm the executed staff action clearly."
)


def get_agent(tools):
    """
    Factory function to build the Staff AI Co-Pilot agent with provided tools.
    """
    return create_agent(
        model="gpt-4o",
        tools=tools,
        checkpointer=InMemorySaver(),
        system_prompt=system_prompt
    )
