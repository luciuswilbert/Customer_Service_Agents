# Order MCP Server

This is an independent Model Context Protocol (MCP) server built with `FastMCP`.

## Purpose
It acts as the secure bridge between the AI Agents and the `CustomerServiceAgent_Orders` DynamoDB table.

## Usage
It exposes the `check_order_status` tool. When executed (`mcp.run()`), it binds to the `stdio` transport. The `order_tracking_agent` connects to this process using `MultiServerMCPClient`, dynamically discovers the tools, and executes them over JSON-RPC.
