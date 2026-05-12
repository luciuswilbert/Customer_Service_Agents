import sys
import os
import asyncio

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../")))

from langchain_core.tools import tool
from langchain_core.messages import HumanMessage
from langgraph.prebuilt import create_react_agent
from backend.agents.shared.llm_setup import get_bedrock_llm
from langchain_mcp_adapters.client import MultiServerMCPClient

llm = get_bedrock_llm()

@tool
async def call_order_tracking_agent(query: str) -> str:
    """Call the order tracking specialist to handle order inquiries, shipment status, and tracking."""
    
    server_script = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../mcp_servers/order_mcp/server.py"))
    
    # Connect to the independent MCP process via stdio
    client = MultiServerMCPClient(
        {
            "order_server": {
                "transport": "stdio",
                "command": "python",
                "args": [server_script],
            }
        }
    )
    
    # Dynamically fetch the tools exposed by the MCP server
    mcp_tools = await client.get_tools()
    
    # Create the Subagent and give it the MCP tools
    order_tracking_subagent = create_react_agent(
        model=llm,
        tools=mcp_tools,
        prompt="You are an Order Tracking Specialist. Help the user track their orders."
    )
    
    # The agent invokes the tools over the stdio protocol asynchronously
    response = await order_tracking_subagent.ainvoke({"messages": [HumanMessage(content=query)]})
    return response["messages"][-1].content
