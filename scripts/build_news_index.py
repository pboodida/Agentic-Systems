# scripts/build_news_index.py
"""
Run locally once (needs network + Vertex AI access): loads Reuters articles
from data/True.csv, chunks them, embeds with Vertex AI, builds a FAISS index
for the News Agent's own dedicated knowledge base — independent of the main
agent's IFC-based RAG index.
"""
import json
import os
import faiss
import numpy as np
import pandas as pd
from google import genai

CSV_PATH = "data/True.csv"
OUTPUT_INDEX_PATH = "data/news_index.faiss"
OUTPUT_CHUNKS_PATH = "data/news_chunks.json"
CHUNK_SIZE = 800
CHUNK_OVERLAP = 150
MAX_ARTICLES = 300  # cap so the index/demo stays manageable; raise if you want more coverage

client = genai.Client(vertexai=True, project="gd-gcp-internship-ds", location="us-central1")


def load_articles(csv_path):
    df = pd.read_csv(csv_path)
    df = df.dropna(subset=["text"]).head(MAX_ARTICLES)
    articles = []
    for _, row in df.iterrows():
        articles.append({
            "title": str(row.get("title", "Untitled")),
            "text": str(row["text"]),
            "date": str(row.get("date", "Unknown date")),
        })
    return articles


def chunk_text(articles):
    chunks = []
    for article in articles:
        text = article["text"]
        start = 0
        while start < len(text):
            piece = text[start:start + CHUNK_SIZE].strip()
            if piece:
                chunks.append({
                    "text": piece,
                    "source": f"{article['title']} ({article['date']})",
                })
            start += CHUNK_SIZE - CHUNK_OVERLAP
    return chunks


def embed_chunks(chunks):
    vectors = []
    for chunk in chunks:
        response = client.models.embed_content(model="text-embedding-004", contents=chunk["text"])
        if not response.embeddings:
            raise RuntimeError(f"Failed to generate embedding for chunk: {chunk['text'][:60]}...")
        vectors.append(response.embeddings[0].values)
    return np.array(vectors, dtype=np.float32)


def main():
    os.makedirs(os.path.dirname(OUTPUT_INDEX_PATH), exist_ok=True)
    articles = load_articles(CSV_PATH)
    print(f"Loaded {len(articles)} articles.")
    chunks = chunk_text(articles)
    print(f"Created {len(chunks)} chunks.")
    vectors = embed_chunks(chunks)
    index = faiss.IndexFlatL2(vectors.shape[1])
    index.add(vectors)
    faiss.write_index(index, OUTPUT_INDEX_PATH)
    with open(OUTPUT_CHUNKS_PATH, "w") as f:
        json.dump(chunks, f, indent=2)
    print(f"Saved index to {OUTPUT_INDEX_PATH} and chunks to {OUTPUT_CHUNKS_PATH}.")


if __name__ == "__main__":
    main()