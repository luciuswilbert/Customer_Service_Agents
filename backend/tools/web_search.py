import os
import asyncio
import threading
from typing import Dict, Any
from langchain.tools import tool
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


async def _search_async(query: str) -> Dict[str, Any]:
    server_params = StdioServerParameters(
        command="npx",
        args=["tavily-mcp@0.2.19"],
        env={**os.environ},
    )

    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()

            result = await session.call_tool(
                "tavily_search",
                arguments={"query": query}
            )

            if result.content:
                return {"results": [block.text for block in result.content if hasattr(block, "text")]}
            return {"results": []}


def _run_in_new_thread(query: str) -> Dict[str, Any]:
    result_container = {}
    error_container = {}

    def thread_target():
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        try:
            result_container["value"] = loop.run_until_complete(_search_async(query))
        except Exception as e:
            error_container["error"] = e
        finally:
            loop.close()

    t = threading.Thread(target=thread_target)
    t.start()
    t.join()

    if "error" in error_container:
        raise error_container["error"]

    return result_container.get("value", {"results": []})


@tool
def web_search(query: str) -> Dict[str, Any]:
    """Search the web for information using the Tavily MCP server."""
    return _run_in_new_thread(query)
