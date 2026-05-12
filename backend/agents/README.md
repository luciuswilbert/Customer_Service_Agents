# AI Agent Layer

This directory contains the cognitive layer of the Customer Service System, built using LangChain and LangGraph.

## Architecture
We use a **Supervisor / Specialist Delegation** pattern:
1. **Supervisor Router (`supervisor_router/`)**: The main entry point. It analyzes the user's intent and routes the task to the correct specialist using LangChain tools.
2. **Specialist Agents (e.g., `order_tracking_agent/`)**: Specialized sub-agents that are experts in one domain. They connect to the backend database via Model Context Protocol (MCP) servers to fetch real data.
3. **Registry (`registry.py`)**: A central configuration file that lists all available specialist agents so the supervisor can dynamically route to them.
4. **Shared Utilities (`shared/`)**: Common logic like LLM initialization (`llm_setup.py`).

## Flow
When adding a new agent:
1. Create a new folder (e.g., `verification_agent/`).
2. Write the LangGraph agent logic.
3. Expose a `@tool` function that invokes the agent.
4. Add the tool to `registry.py`.
