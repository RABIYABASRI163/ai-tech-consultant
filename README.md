\# AI Tech Consultant



A Python-based prototype containing three workflows.



\## Task 1 – Knowledge Brain

\- Crawls Brilliant Directories support documentation.

\- Processes articles into searchable chunks.

\- Generates local embeddings.

\- Retrieves relevant documentation using semantic search.

\- Provides a FastAPI search endpoint.



\## Task 2 – Inbox Agent

\- Classifies 50 synthetic support emails.

\- Generates draft replies using templates and retrieved documentation.

\- Supports human review and feedback.

\- Tracks approval streaks for automation eligibility.



\## Task 3 – Meeting to Scope of Work

\- Extracts requirements from meeting transcripts.

\- Generates clarification questions.

\- Checks documentation and estimates work.

\- Detects scope changes.

\- Generates proposals requiring human approval.



\## Technology

Python, FastAPI, Sentence Transformers, JSON, and local semantic retrieval.



\## Running the project



Task 1 API:

```powershell

cd task1-knowledge-brain/api

uvicorn main:app --reload

```



Task 3:

```powershell

python task3-meeting-to-scope/run\_workflow.py

```



Task 2 scripts are located in `task2-inbox-agent`.



\## Limitations

\- Task 2 uses deterministic local classification and reply templates.

\- Task 3 contains deterministic components.

\- Example emails and meeting transcripts are prepared test data.

\- Claude has not yet been integrated as the central model.

\- This project is a prototype, not a production deployment.

