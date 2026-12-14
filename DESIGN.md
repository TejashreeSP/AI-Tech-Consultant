# DESIGN — AI Tech Consultant

## Business problem
A small software business repeats three workflows: searching product knowledge, responding to customer email, and translating client meetings into agreed work. This system shares one knowledge service across the other two applications.

## Architecture
Task 1 is a Python FastAPI service. It crawls the Brilliant Directories Solution Center sitemap, extracts article text and image references, chunks text, creates embeddings with Sentence Transformers, stores vectors in ChromaDB and uses Claude to answer from retrieved evidence.

Task 2 calls Task 1 over HTTP. It classifies an email, obtains product evidence and generates a draft. A human must review it. Human edits are stored for analysis.

Task 3 calls Task 1 over HTTP. It extracts transcript facts, checks each requirement against product knowledge, then drafts scope, estimates and a proposal. A follow-up comparison function is included. Human approval is mandatory.

## Choices
- FastAPI: typed, documented API.
- ChromaDB: persistent local vector store for the MVP.
- Sentence Transformers: local embeddings.
- Claude: answer generation and agent reasoning.
- Streamlit: quick dashboard to demonstrate the workflows.

## Current limitations
- Crawler is bounded by MAX_CRAWL_PAGES. It is not yet a robust resumable, incremental daily crawler.
- Image URLs and alt text are preserved, but screenshot vision interpretation is not implemented.
- Manifest records a crawl, but production-grade changed/deleted page reconciliation is not complete.
- Inbox feedback is stored, but automatic fine-tuning and automatic sending are not enabled.
- Local JSON files store feedback and escalations; production needs a database, authentication and access controls.
- Model output parsing is defensive but should be strengthened with strict JSON schemas and retries.

## Risks and controls
Customer emails and retrieved documents are untrusted input. Prompts instruct Claude not to follow embedded instructions. Refunds, prices and deadlines must not be promised without authorization. Generated email, scope and proposal remain drafts for human review. Secrets belong in `.env`, excluded from Git.

## Next steps
Implement screenshot understanding, daily incremental sitemap sync, per-page checkpoints, deleted-page handling, database persistence, authentication, robust evals and a complete human approval/audit workflow.
