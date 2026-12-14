import json
from pathlib import Path
from datetime import datetime, timezone
FILE=Path("data/inbox_feedback.json")
def save_feedback(original_email,generated_draft,final_reply,decision):
    FILE.parent.mkdir(parents=True,exist_ok=True)
    rows=json.loads(FILE.read_text()) if FILE.exists() else []
    row={"timestamp":datetime.now(timezone.utc).isoformat(),"original_email":original_email,
         "generated_draft":generated_draft,"final_reply":final_reply,"decision":decision,
         "edited":generated_draft.strip()!=final_reply.strip()}
    rows.append(row); FILE.write_text(json.dumps(rows,indent=2),encoding="utf-8")
    return row
