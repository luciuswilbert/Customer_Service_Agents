import sys
import os

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../")))

from langgraph.prebuilt import create_react_agent
from backend.agents.shared.llm_setup import get_bedrock_llm

from backend.agents.registry import REGISTERED_SUBAGENT_TOOLS

# 1. Initialize the LLM
llm = get_bedrock_llm()

# =====================================================================
# MAIN AGENT (SUPERVISOR)
# =====================================================================

supervisor_agent = create_react_agent(
    model=llm,
    tools=REGISTERED_SUBAGENT_TOOLS,
    prompt=(
        "You are a Supervisor Agent for an E-commerce system. "
        "Your job is to route user requests to the correct specialist subagents using your tools. "
        "Analyze the user's request and call the appropriate subagent tool to fulfill it. "
        "Do not attempt to answer questions yourself if a subagent tool exists for that purpose."
    )
)
