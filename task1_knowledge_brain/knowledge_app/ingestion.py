import hashlib, json
from pathlib import Path
from .crawler import crawl
from .retrieval import upsert_chunks
MANIFEST = Path("data/ingestion_manifest.json")

def make_chunks(article, size=180, overlap=25):
    words, chunks, start, idx = article["text"].split(), [], 0, 0
    while start < len(words):
        part = " ".join(words[start:start+size])
        if not part: break
        digest = hashlib.sha1((article["url"] + str(idx) + part).encode()).hexdigest()[:18]
        chunks.append({"id": digest, "text": f"Article: {article['title']}\n{part}",
            "metadata": {"url": article["url"], "title": article["title"],
                         "chunk": idx, "images": json.dumps(article.get("images", []))}})
        idx += 1
        start += max(1, size-overlap)
    return chunks

def run_ingestion():
    result = crawl()
    chunks = [c for a in result["processed"] for c in make_chunks(a)]
    stored = upsert_chunks(chunks)
    MANIFEST.parent.mkdir(parents=True, exist_ok=True)
    MANIFEST.write_text(json.dumps({"discovered": result["discovered"],
        "processed_urls": [a["url"] for a in result["processed"]],
        "errors": result["errors"], "chunks_stored": stored}, indent=2), encoding="utf-8")
    return {**result, "chunks_stored": stored}
