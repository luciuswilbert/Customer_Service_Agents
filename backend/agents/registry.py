from backend.agents.order_tracking_agent.agent import call_order_tracking_agent

# Add new subagent tools here as they are developed
REGISTERED_SUBAGENT_TOOLS = [
    call_order_tracking_agent,
]
