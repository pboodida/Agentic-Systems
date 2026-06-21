# src/agents/tools/document_search.py
import os
from langchain_google_vertexai import VertexAIEmbeddings
from langchain_community.vectorstores import FAISS

# 1. Dynamically calculate the absolute path to the project root
CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.abspath(os.path.join(CURRENT_DIR, "..", "..", ".."))
VECTOR_STORE_DIR = os.path.join(PROJECT_ROOT, "data", "faiss_p1")
GCP_PROJECT = "gd-gcp-internship-ds"

print("🧠 Initializing LangChain Vertex AI Embeddings...")
embeddings = VertexAIEmbeddings(
    model="text-embedding-004",
    project=GCP_PROJECT,
    location="us-central1"
)

# 2. PROACTIVE FIX: Explicitly define vector_store at the global level
vector_store = None

print(f"📦 Loading LangChain FAISS Index from {VECTOR_STORE_DIR}...")
try:
    if os.path.exists(VECTOR_STORE_DIR):
        vector_store = FAISS.load_local(
            folder_path=VECTOR_STORE_DIR, 
            embeddings=embeddings, 
            allow_dangerous_deserialization=True
        )
        print("✅ FAISS Index loaded successfully!")
    else:
        print(f"❌ FAISS Directory does not exist at path: {VECTOR_STORE_DIR}")
except Exception as e:
    print(f"❌ Failed to load FAISS index during startup: {e}")


def search_internal_documents(query: str) -> str:
    """
    Searches the private internal document knowledge base for content relevant to a query.
    """
    print(f"\n🔍 [RAG Tool] Agent requested search for: '{query}'")
    
    # Safely evaluate global variable reference
    if vector_store is None:
        return "Error: Internal database failed to initialize properly at startup. Verify index files exist in /data/faiss_p1."
        
    try:
        docs = vector_store.similarity_search(query, k=5)
        if not docs:
            return "No relevant internal information found."

        results = []
        for rank, doc in enumerate(docs):
            source = doc.metadata.get('source', 'unknown')
            results.append(f"[Source: {source}]\n{doc.page_content}")

        return "\n\n---\n\n".join(results)

    except Exception as e:
        print(f"❌ [RAG Tool Error]: {str(e)}")
        return f"Error executing document search: {str(e)}"