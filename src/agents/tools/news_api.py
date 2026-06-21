# src/agents/tools/news_api.py
from fastapi import FastAPI
from pydantic import BaseModel
from src.agents.tools.news_search import search_news

app = FastAPI(title="Independent News Agent Microservice")

class NewsRequest(BaseModel):
    topic: str

@app.post("/api/news")
async def process_news_request(request: NewsRequest):
    print(f"📥 [News Agent Service] Received delegation task: {request.topic}")
    try:
        summary = search_news(request.topic)
        return {"status": "success", "news_summary": summary}
    except Exception as e:
        return {"status": "error", "news_summary": f"Failed to retrieve news: {str(e)}"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)