# Model Context Protocol (MCP) Capability Layer

This directory contains all the standalone executable servers that bridge the gap between our AI Agents and our backend databases/APIs.

## Architecture
We use the **Model Context Protocol (MCP)** via the `FastMCP` framework. 
Instead of AI agents directly connecting to databases (which creates messy, tightly-coupled code), we build independent MCP servers. The agents launch these servers as subprocesses and communicate with them via standard input/output (`stdio`) streams.

This isolation guarantees that our AI logic is entirely separate from our data fetching logic, making it extremely scalable and secure.

## Servers
- **`order_mcp/`**: Handles querying DynamoDB for shipping status.
- *(Future)* **`verification_mcp/`**: Will handle OTP generation and validation.
- *(Future)* **`case_management_mcp/`**: Will handle logging human-handoff support tickets.
