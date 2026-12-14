from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from pathlib import Path
import json, uuid
from .rag import answer_question
from .ingestion import run_ingestion
app = FastAPI(title="AI Tech Consultant - Knowledge Brain")
ESCALATIONS = Path("data/escalations.json")
class Query(BaseModel):
    question: str = Field(min_length=3, max_length=4000)
class Escalation(BaseModel):
    question: str
    reason: str = "Insufficient evidence"
class Resolution(BaseModel):
    answer: str = Field(min_length=2)
@app.get("/health")
def health(): return {"status":"ok","service":"knowledge-brain"}
@app.post("/query")
def query(p: Query):
    try: return answer_question(p.question)
    except Exception as e: raise HTTPException(500, str(e))
@app.post("/ingestion/run")
def ingest():
    try: return run_ingestion()
    except Exception as e: raise HTTPException(500, str(e))
@app.get("/ingestion/status")
def status():
    p=Path("data/ingestion_manifest.json")
    return json.loads(p.read_text()) if p.exists() else {"status":"not_run"}
@app.post("/escalations")
def create_escalation(p: Escalation):
    ESCALATIONS.parent.mkdir(parents=True,exist_ok=True)
    rows=json.loads(ESCALATIONS.read_text()) if ESCALATIONS.exists() else []
    item={"id":str(uuid.uuid4()),"question":p.question,"reason":p.reason,"status":"open"}
    rows.append(item); ESCALATIONS.write_text(json.dumps(rows,indent=2))
    return item
@app.post("/escalations/{item_id}/resolve")
def resolve(item_id: str,p: Resolution):
    rows=json.loads(ESCALATIONS.read_text()) if ESCALATIONS.exists() else []
    for item in rows:
        if item["id"]==item_id:
            item.update({"answer":p.answer,"status":"resolved"})
            ESCALATIONS.write_text(json.dumps(rows,indent=2)); return item
    raise HTTPException(404,"Escalation not found")
