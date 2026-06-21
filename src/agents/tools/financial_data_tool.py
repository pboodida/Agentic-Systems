# src/agents/tools/financial_data_tool.py
import threading
import asyncio
from mcp import ClientSession, StdioServerParameters, types
from mcp.client.stdio import stdio_client

# Define the server parameters to use the local Docker image you just built
MCP_SERVER_PARAMS = StdioServerParameters(
    command="docker",
    args=["run", "-i", "--rm", "mcp/fetch"]
)

# Hardcoded target endpoints as required by Phase 3
FINANCIAL_SOURCES = {
    "stocks": "https://finance.yahoo.com/markets/stocks/most-active/",
    "crypto": "https://finance.yahoo.com/markets/crypto/all/",
    "currencies": "https://finance.yahoo.com/markets/currencies/"
}

async def _fetch_from_mcp(url: str) -> str:
    """Async helper to connect to MCP and call the fetch tool."""
    try:
        async with stdio_client(MCP_SERVER_PARAMS) as (read, write):
            async with ClientSession(read, write) as session:
                await session.initialize()
                
                # The MCP fetch server exposes a standard tool named "fetch"
                result = await session.call_tool("fetch", {"url": url})
                
                if result.content and len(result.content) > 0:
                    content_item = result.content[0]
                    # Safely check if the content is text before extracting it
                    if isinstance(content_item, types.TextContent):
                        return content_item.text
                    else:
                        return f"Error: MCP returned non-text content type ({type(content_item).__name__})."
                        
                return "No content returned from MCP server."
    except Exception as e:
        return f"MCP Server Error: {str(e)}"

def _run_async_safely(coro):
    """Safely executes an async coroutine without colliding with Streamlit's event loop."""
    result = []
    error = []

    def run_in_thread():
        try:
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            result.append(loop.run_until_complete(coro))
        except Exception as e:
            error.append(e)
        finally:
            loop.close()

    thread = threading.Thread(target=run_in_thread)
    thread.start()
    thread.join()

    if error:
        return f"Execution Error: {str(error[0])}"
    return result[0]

def financial_data_tool(category: str) -> str:
    """
    Fetches live financial data using a secure MCP (Model Context Protocol) server.
    
    Use this tool ONLY when the user asks about live markets for:
    - "stocks"
    - "crypto"
    - "currencies"
    
    Args:
        category (str): Must be exactly one of: 'stocks', 'crypto', or 'currencies'.
        
    Returns:
        str: Raw markdown data fetched directly from the Yahoo Finance endpoint.
    """
    category = category.lower().strip()
    if category not in FINANCIAL_SOURCES:
        return f"Error: '{category}' is not a valid category. Choose from: stocks, crypto, currencies."
        
    target_url = FINANCIAL_SOURCES[category]
    print(f"\n📈 [Financial Tool] Instructing MCP Docker Server to fetch: {target_url}")
    
    return _run_async_safely(_fetch_from_mcp(target_url))