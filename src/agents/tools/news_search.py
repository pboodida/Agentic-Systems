# src/agents/tools/news_search.py
import faiss, json
import numpy as np
from google import genai

client = genai.Client(vertexai=True, project="gd-gcp-internship-ds", location="us-central1")

_index = faiss.read_index("data/news_index.faiss")
with open("data/news_chunks.json", "r") as f:
    _chunks = json.load(f)


def search_news(topic: str) -> str:
    """
    Searches the News Agent's dedicated knowledge base for the latest
    available information on a specific topic.

    Args:
        topic (str): The topic to search for.

    Returns:
        str: The most relevant excerpts found, labeled with source, or a
        message if nothing relevant is found.
    """
    response = client.models.embed_content(model="text-embedding-004", contents=topic)
    if not response.embeddings:
        return "Error: Could not generate embeddings for the query."

    vector = np.array(response.embeddings[0].values, dtype=np.float32).reshape(1, -1)
    _, indices = _index.search(vector, 3)

    results = []
    for idx in indices[0]:
        if idx != -1 and idx < len(_chunks):
            chunk = _chunks[idx]
            results.append(f"[{chunk.get('source', 'unknown')}]\n{chunk.get('text', '')}")

    return "\n\n---\n\n".join(results) if results else "No relevant information found in the news knowledge base."