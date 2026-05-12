# Supervisor Router

The Supervisor Router is the central "brain" and main entry point for the AI Agent layer.

## Responsibility
Instead of answering questions directly, the Supervisor acts as a traffic cop. It uses LangGraph's tool-based routing pattern. It reads the user's message, determines the intent, and then calls the appropriate Specialist sub-agent as a tool.

## Dynamic Tool Loading
To maintain scalability, the Supervisor does not hardcode imports for every agent. Instead, it imports `REGISTERED_SUBAGENT_TOOLS` from `backend/agents/registry.py`. As the system grows to tens or hundreds of agents, the router code never needs to be modified.

## Usage
Run `test_router.py` to simulate a customer asking a question and watch the routing in action.
