from anthropic import Anthropic
from dotenv import load_dotenv
import os, json
from .knowledge_client import check_product_knowledge
load_dotenv()

def _claude_json(system,prompt):
    key=os.getenv("ANTHROPIC_API_KEY")
    if not key: raise RuntimeError("Set ANTHROPIC_API_KEY in .env.")
    client=Anthropic(api_key=key)
    msg=client.messages.create(model=os.getenv("ANTHROPIC_MODEL","claude-3-5-sonnet-latest"),
        max_tokens=1800,system=system,messages=[{"role":"user","content":prompt}])
    raw="".join(b.text for b in msg.content if getattr(b,"type","")=="text")
    try: return json.loads(raw[raw.find("{"):raw.rfind("}")+1])
    except Exception: return {"review_required":True,"raw_output":raw}

def analyse_meeting(transcript):
    words=transcript.split()
    chunks=[" ".join(words[i:i+500]) for i in range(0,len(words),450)] or [transcript]
    extracted=[]
    for n,chunk in enumerate(chunks,1):
        extracted.append(_claude_json(
          "Extract only facts from a client meeting. Do not invent requirements. Return JSON.",
          f"Return keys requirements, decisions, constraints, open_questions. Separate facts and assumptions. Part {n}:\n{chunk}"))
    checks=[]
    for part in extracted:
        for req in part.get("requirements",[]):
            question=req if isinstance(req,str) else json.dumps(req)
            try: checks.append({"requirement":question,"knowledge":check_product_knowledge(question)})
            except Exception as e: checks.append({"requirement":question,"knowledge_error":str(e)})
    result=_claude_json(
      "Act as a senior technical consultant. Be cautious. Return JSON only.",
      "Return keys scope (objective, deliverables, exclusions, assumptions, acceptance_criteria, open_questions), "
      "estimate (tasks with low_hours, likely_hours, high_hours, assumptions), proposal "
      "(executive_summary, solution, milestones, pricing_assumptions, risks, next_steps), review_required. "
      "Set review_required true. Do not invent prices or delivery commitments.\n"
      f"Meeting extraction: {json.dumps(extracted)}\nFeasibility evidence: {json.dumps(checks)}")
    result["extracted_meeting_data"]=extracted
    result["feasibility_checks"]=checks
    result["review_required"]=True
    return result

def compare_followup(approved_scope,followup_transcript):
    return _claude_json("Compare new meeting facts with an approved baseline. Return JSON only.",
      "Return keys added, modified, removed, potentially_out_of_scope, questions, revised_estimate_notes. "
      "Do not treat unapproved suggestions as agreed scope.\n"
      f"Approved baseline: {json.dumps(approved_scope)}\nFollow-up: {followup_transcript}")
