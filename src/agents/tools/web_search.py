# src/agents/tools/web_search.py
import os
from tavily import TavilyClient

def web_search(query: str) -> str:
    """
    Searches the public internet for current events, news, or external market data.
    Do NOT use this for internal company financials or private documents.
    
    Args:
        query (str): The specific search query for the web.
        
    Returns:
        str: A clean summary of search results from the internet.
    """
    print(f"\n🌐 [Web Tool] Agent requested web search for: '{query}'")
    
    # Retrieve the API key from the environment
    api_key = os.getenv("TAVILY_API_KEY")
    if not api_key:
        print("❌ [Web Tool Error]: TAVILY_API_KEY missing from environment variables.")
        return "Error: Web search is unconfigured due to a missing API key."

    try:
        # Initialize the official Tavily client
        client = TavilyClient(api_key=api_key)
        
        # 'search_depth="advanced"' optimizes results for financial and analytical queries
        response = client.search(query=query, search_depth="advanced", max_results=3)
        
        results = response.get("results", [])
        if not results:
            print("❌ [Web Tool] Tavily returned no results.")
            return "No relevant information found on the web."
            
        # Format the structured results beautifully for your Executor Agent
        formatted_results = []
        for rank, item in enumerate(results):
            title = item.get("title", "No Title")
            snippet = item.get("content", "")
            url = item.get("url", "")
            formatted_results.append(f"[{rank + 1}] Title: {title}\nURL: {url}\nContent: {snippet}\n")
            
        return "\n---\n".join(formatted_results)

    except Exception as e:
        print(f"❌ [Web Tool Error]: {str(e)}")
        return f"Error executing web search via Tavily: {str(e)}"