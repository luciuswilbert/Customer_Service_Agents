import os
from langchain.tools import tool
from typing import Dict, Any
# pyrefly: ignore [missing-import]
from tavily import TavilyClient

# Initialize Tavily client
# It automatically reads TAVILY_API_KEY from the environment
tavily_client = TavilyClient()

@tool
def web_search(query: str) -> Dict[str, Any]:
    """Search the web for information"""
    return tavily_client.search(query)