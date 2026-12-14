from anthropic import Anthropic
from dotenv import load_dotenv
import os, json
from .knowledge_client import ask_knowledge_brain
load_dotenv()
CATEGORIES=["how-to","troubleshooting","project-request","refund-cancellation",
            "complaint","quote-request","follow-up","other"]

def process_email(email_text):
    knowledge=ask_knowledge_brain(email_text)
    key=os.getenv("ANTHROPIC_API_KEY")
    if not key: raise RuntimeError("Set ANTHROPIC_API_KEY in .env.")
    client=Anthropic(api_key=key)
    prompt=("Classify this customer email and draft a safe professional reply. Return ONLY JSON "
      "with keys category, urgency, summary, draft, risk_level, human_approval_required, next_action. "
      f"Allowed categories: {CATEGORIES}. Never promise refunds, prices, deadlines or changes without "
      "evidence. If evidence is missing, say a specialist will follow up.\n\n"
      f"Customer email:\n{email_text}\n\nKnowledge result:\n{json.dumps(knowledge)}")
    msg=client.messages.create(model=os.getenv("ANTHROPIC_MODEL","claude-3-5-sonnet-latest"),
        max_tokens=1000,system="You are a careful customer support assistant. Return valid JSON only.",
        messages=[{"role":"user","content":prompt}])
    raw="".join(b.text for b in msg.content if getattr(b,"type","")=="text")
    try: data=json.loads(raw[raw.find("{"):raw.rfind("}")+1])
    except Exception:
        data={"category":"other","urgency":"normal","summary":"JSON parsing failed",
              "draft":raw,"risk_level":"high","human_approval_required":True,"next_action":"Review manually"}
    data["sources"]=knowledge.get("sources",[])
    data["knowledge_status"]=knowledge.get("status")
    data["human_approval_required"]=True
    return data
