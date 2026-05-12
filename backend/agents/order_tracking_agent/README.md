# Order Tracking Agent

This is a specialized LangChain sub-agent dedicated entirely to handling user inquiries about their orders (e.g., "Where is my package?").

## How it Works
1. It is invoked by the Supervisor Router whenever a user's intent is classified as "Order Tracking".
2. It uses the Model Context Protocol (MCP) to connect to the independent `order_mcp` server.
3. By fetching tools via `MultiServerMCPClient`, it gains the ability to execute the `check_order_status` tool.
4. The tool fetches live data from the AWS DynamoDB `CustomerServiceAgent_Orders` table.
5. The LLM synthesizes the JSON response into a friendly customer service reply.

## Asynchronous Execution
Because it communicates with the MCP server over standard input/output (`stdio`), the initialization and execution of this agent is entirely asynchronous.
