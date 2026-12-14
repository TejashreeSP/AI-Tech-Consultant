from fastapi import FastAPI
from pydantic import BaseModel, Field
from .email_agent import process_email
from .feedback import save_feedback
app=FastAPI(title="Inbox Agent")
class EmailInput(BaseModel): email:str=Field(min_length=5)
class FeedbackInput(BaseModel):
    original_email:str
    generated_draft:str
    final_reply:str
    decision:str
@app.post("/process")
def process(p:EmailInput): return process_email(p.email)
@app.post("/feedback")
def feedback(p:FeedbackInput):
    return save_feedback(p.original_email,p.generated_draft,p.final_reply,p.decision)
