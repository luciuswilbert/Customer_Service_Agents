import sys
import os

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../")))

from langchain_core.tools import tool
from langchain_core.messages import HumanMessage
from langgraph.prebuilt import create_react_agent
from backend.agents.shared.llm_setup import get_bedrock_llm

llm = get_bedrock_llm()

# Dummy tool for the Order Tracking subagent
@tool
def check_order_status(order_id: str) -> str:
    """Lookup the status of a customer's order using their order ID."""
    # In the future, this will be an MCP server call to DynamoDB
    return f"Order {order_id} has been shipped and is in transit."

# Create the Order Tracking Subagent
order_tracking_subagent = create_react_agent(
    model=llm,
    tools=[check_order_status],
    prompt="You are an Order Tracking Specialist. Help the user track their orders."
)

@tool
def call_order_tracking_agent(query: str) -> str:
    """Call the order tracking specialist to handle order inquiries, shipment status, and tracking."""
    # This acts as the bridge for the Supervisor
    response = order_tracking_subagent.invoke({"messages": [HumanMessage(content=query)]})
    return response["messages"][-1].content
