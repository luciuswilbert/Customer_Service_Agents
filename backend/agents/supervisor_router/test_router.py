import sys
import os

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../")))

from langchain_core.messages import HumanMessage
from backend.agents.supervisor_router.router import supervisor_agent

import asyncio

async def test_supervisor_routing():
    print("Testing Supervisor Routing (Order Tracking)...")
    question = "Can you check on order #99283?"
    print(f"Message: {question}")
    
    # We must use ainvoke because the subagent tools are now asynchronous
    response = await supervisor_agent.ainvoke({"messages": [HumanMessage(content=question)]})
    
    # LangGraph returns a dictionary containing the message history. 
    # The last message is the final response.
    final_message = response["messages"][-1].content
    print(f"Supervisor Final Response: {final_message}\n")

if __name__ == "__main__":
    print("--- Supervisor Agent Tools Test ---")
    # Fix for Windows issues with MCP
    if sys.platform == "win32":
        if not isinstance(asyncio.get_event_loop_policy(), asyncio.WindowsProactorEventLoopPolicy):
            asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())
            
    try:
        asyncio.run(test_supervisor_routing())
        print("Testing complete. Please verify the console output.")
    except Exception as e:
        print(f"Test failed with error: {e}")
