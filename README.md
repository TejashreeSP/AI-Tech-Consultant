# AI Tech Consultant

A three-part AI assistant for software/service businesses.

- **Task 1 — Knowledge Brain:** crawls help-centre articles, indexes text, retrieves evidence, answers with citations and records escalations.
- **Task 2 — Inbox Agent:** classifies customer emails, calls the Knowledge Brain API and drafts a human-reviewable reply.
- **Task 3 — Meeting to Scope:** analyses transcripts, checks feasibility through the same API, and drafts scope, estimates and proposals.

## Stack
Python 3.11+, FastAPI, ChromaDB, Sentence Transformers, Anthropic Claude API, Streamlit.

The capstone brief permits Python for Task 2 when the student does not know TypeScript. Each task remains in Python; no mixed-language task.

## Architecture
```mermaid
flowchart TD
 A[Help-centre sitemap] --> B[Task 1 Knowledge Brain]
 B --> C[(Chroma vector store)]
 B --> D[FastAPI Knowledge API]
 D --> E[Task 2 Inbox Agent]
 D --> F[Task 3 Meeting to Scope]
 E --> G[Human review and feedback]
 F --> H[Human approval]
 I[Streamlit dashboard] --> D
 I --> E
 I --> F
```

## Windows setup (VS Code terminal / PowerShell)
```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
Copy-Item .env.example .env
```
Add your Anthropic API key to `.env`. Never upload `.env` to GitHub.

## Run
```powershell
python run.py
```
Dashboard: http://localhost:8501  
API documentation: http://localhost:8000/docs

The first embedding model download can take several minutes. Start with the configured small crawl limit. Increase it only after checking source policies and server load.

## Workflow
1. Run ingestion from the Knowledge Brain tab.
2. Ask a question and inspect source URLs.
3. Paste a customer email into Inbox Agent and review/edit its draft.
4. Paste a meeting transcript into Meeting to Scope.
5. Treat all generated outputs as drafts requiring human approval.

## API
`POST /query`, `POST /ingestion/run`, `GET /ingestion/status`, `POST /escalations`, `POST /escalations/{id}/resolve`, `GET /health`.

Task 2 and Task 3 call Task 1 over HTTP; they do not import its retrieval implementation.

## Important
This is a runnable capstone MVP/starter, not proof that every rubric item is complete. Screenshot vision interpretation, robust daily incremental sync/removal handling, per-page resumable checkpoints, real email delivery, autonomy safeguards and production security need further implementation and testing. `EVALS.md` marks results as PENDING. Replace them only with measurements from tests you actually run. Use real role-play transcripts and preserve your AI coding-assistant conversation history.
