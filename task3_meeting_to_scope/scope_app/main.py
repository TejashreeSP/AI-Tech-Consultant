from fastapi import FastAPI
from pydantic import BaseModel,Field
from .agents import analyse_meeting,compare_followup
app=FastAPI(title="Meeting to Scope")
class Transcript(BaseModel): transcript:str=Field(min_length=20)
class Followup(BaseModel):
    approved_scope:dict
    transcript:str=Field(min_length=20)
@app.post("/analyse")
def analyse(p:Transcript): return analyse_meeting(p.transcript)
@app.post("/compare-followup")
def compare(p:Followup): return compare_followup(p.approved_scope,p.transcript)
