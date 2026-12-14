import os, requests
BASE=os.getenv("KNOWLEDGE_API_URL","http://127.0.0.1:8000")
def check_product_knowledge(question):
    r=requests.post(f"{BASE}/query",json={"question":question},timeout=60)
    r.raise_for_status()
    return r.json()
