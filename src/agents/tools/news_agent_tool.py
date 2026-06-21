# src/agents/tools/news_agent_tool.py
import requests

def fetch_news_from_agent(topic: str) -> str:
    """
    Delegates a news search task to a specialized, independent News Agent
    microservice. Use this tool for the latest information on a specific
    topic from the News Agent's own dedicated knowledge base.
    """
    # src/agents/tools/news_agent_tool.py — only this one line changes
    url = "http://news_agent:8000/api/news"  # was http://127.0.0.1:8000/api/news
    payload = {"topic": topic}

    try:
        response = requests.post(url, json=payload, timeout=15)
        if response.status_code == 200:
            data = response.json()
            return f"--- External News Agent Report ---\n{data.get('news_summary', 'No news found.')}"
        else:
            return f"❌ Error: External News Agent returned status code {response.status_code}"
    except requests.exceptions.RequestException as e:
        return f"❌ Error connecting to external News Agent microservice: {str(e)}"