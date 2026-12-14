from pathlib import Path
import chromadb
from chromadb.utils.embedding_functions import SentenceTransformerEmbeddingFunction
from .config import CHROMA_PATH
_client = None
_collection = None

def collection():
    global _client, _collection
    if _collection is None:
        Path(CHROMA_PATH).mkdir(parents=True, exist_ok=True)
        _client = chromadb.PersistentClient(path=CHROMA_PATH)
        ef = SentenceTransformerEmbeddingFunction(model_name="sentence-transformers/all-MiniLM-L6-v2")
        _collection = _client.get_or_create_collection(name="help_center", embedding_function=ef)
    return _collection

def upsert_chunks(chunks):
    if not chunks: return 0
    collection().upsert(ids=[x["id"] for x in chunks],
                        documents=[x["text"] for x in chunks],
                        metadatas=[x["metadata"] for x in chunks])
    return len(chunks)

def search(query, limit=5):
    col = collection()
    if col.count() == 0: return []
    res = col.query(query_texts=[query], n_results=min(limit, col.count()))
    out = []
    for i, doc in enumerate(res["documents"][0]):
        out.append({"text": doc, "metadata": res["metadatas"][0][i],
                    "distance": res["distances"][0][i]})
    return out
