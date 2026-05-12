import sys
import os

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../")))

from langchain_core.messages import HumanMessage
from backend.agents.supervisor_router.router import supervisor_agent

def test_supervisor_routing():
    print("Testing Supervisor Routing (Order Tracking)...")
    question = "Can you check on order #99283?"
    print(f"Message: {question}")
    
    response = supervisor_agent.invoke({"messages": [HumanMessage(content=question)]})
    
    # LangGraph returns a dictionary containing the message history. 
    # The last message is the final response.
    final_message = response["messages"][-1].content
    print(f"Supervisor Final Response: {final_message}\n")

if __name__ == "__main__":
    print("--- Supervisor Agent Tools Test ---")
    try:
        test_supervisor_routing()
        print("Testing complete. Please verify the console output.")
    except Exception as e:
        print(f"Test failed with error: {e}")
