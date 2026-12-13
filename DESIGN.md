\# AI Tech Consultant — System Design



\## 1. Project Overview



This project is a Python-based prototype that implements three workflows for a technology consulting business:



1\. Knowledge Brain — retrieves relevant support documentation and provides information to support questions.

2\. Inbox Agent — classifies customer emails, retrieves relevant documentation and prepares reply drafts for human review.

3\. Meeting to Scope — processes client meeting requirements, identifies scope changes, estimates development effort and generates a project proposal.



The system is designed to reduce repetitive work while keeping important decisions under human control.



\## 2. Overall Architecture



The project uses a modular architecture. Each workflow has its own folder, processing logic, input data and output files.



\### Main components



\- Python: core workflow implementation.

\- FastAPI: exposes the Knowledge Brain retrieval API.

\- Sentence Transformers: generates local text embeddings for document retrieval.

\- JSON: stores structured data, evaluation results and workflow outputs.

\- Requests: allows other workflows to communicate with the Knowledge Brain API.

\- Git: manages source code and project history.



The root-level `run\_all.py` script starts or reuses the Knowledge Brain API and executes the automated workflows.



\## 3. Task 1 — Knowledge Brain



\### Objective



Build a searchable knowledge base from the Brilliant Directories support documentation.



\### Processing workflow



1\. Read the support sitemap.

2\. Identify article URLs.

3\. Download and parse article content.

4\. Divide article content into smaller chunks.

5\. Generate local embeddings for the chunks.

6\. Convert incoming questions into embeddings.

7\. Compare question embeddings with document embeddings.

8\. Return the most relevant results with article titles and source URLs.



\### Retrieval design



The retrieval component uses Sentence Transformers with the `all-MiniLM-L6-v2` model. It compares normalized embeddings using similarity scoring.



The retrieval process also filters empty or link-only chunks and removes duplicate article results.



The FastAPI application exposes a `/search` endpoint that accepts a query and returns matching documentation.



\### Output



The API returns relevant documentation content, article titles and source URLs. These results can be used by the Inbox Agent.



\### Limitations



The current implementation primarily performs document retrieval. It should not be represented as a fully validated generative question-answering system. Retrieval quality depends on the quality of the source content and similarity ranking.



\## 4. Task 2 — Inbox Agent



\### Objective



Automate initial customer email processing while maintaining human control over replies and sensitive cases.



\### Processing workflow



1\. Load customer emails.

2\. Parse email content.

3\. Classify each email into a support category.

4\. Identify cases requiring human review.

5\. Query the Knowledge Brain API for relevant documentation.

6\. Generate a reply draft using category-based templates and retrieved documentation.

7\. Store drafts and review information.

8\. Allow a human reviewer to approve, edit or reject drafts.



\### Classification



The current classifier uses local deterministic rules to identify categories such as billing, refunds, technical issues, account access, security, complaints and feature requests.



The classifier was evaluated against a fixed set of 20 labelled cases.



\### Reply generation



The reply drafter retrieves documentation through the Task 1 API and uses category-based templates to prepare responses.



Previously approved feedback can be reused for similar categories. This is a basic feedback-reuse mechanism, not a trained machine-learning model.



\### Human review and safety



Sensitive cases are flagged for human review. The current system does not automatically send emails.



An approval-streak tracker checks whether a category has reached the required 20 unchanged approvals. This is an eligibility mechanism and does not itself implement automatic sending.



\## 5. Task 3 — Meeting to Scope



\### Objective



Convert client meeting discussions into structured requirements, estimates, scope changes and a project proposal.



\### Agent responsibilities



The workflow is organized into six logical agents:



1\. Extractor: identifies requirements from meeting transcripts and assigns requirement IDs, categories, priorities and confidence information.

2\. Questioner: identifies missing information and prepares clarification questions.

3\. Knowledge Checker: retrieves relevant support documentation and records knowledge-check results.

4\. Estimator: prepares development effort estimates using available requirement information and assumptions.

5\. Diff Agent: compares requirements across meetings and identifies additions, modifications, removals and unchanged items.

6\. Writer: generates structured proposal and scope outputs.



\### Scope change management



The system compares requirements across meetings. Changes are recorded so that additions, removals and modifications can be reviewed.



Out-of-scope requests and changes requiring approval are identified instead of being silently accepted.



\### Human approval



The proposal is kept in a pending-approval state. Human approval is required before changes are accepted or a proposal is treated as approved.



No client communication is automatically sent by this workflow.



\### Limitations



The current implementation uses saved requirement and transcript data. Its prepared meeting dialogues are fictional test inputs, not recordings of actual client meetings. Knowledge-check results may require manual verification, and estimates depend on the completeness of requirements.



\## 6. Integration and Execution



The workflows are connected through local files and the Knowledge Brain API.



The root `run\_all.py` script:



1\. Checks whether the Knowledge Brain API is already running.

2\. Starts the API if necessary.

3\. Executes email classification.

4\. Executes reply drafting.

5\. Executes the meeting-to-scope workflow.



This provides a unified execution entry point for the prototype.



\## 7. Safety and Human Oversight



The system follows a human-in-the-loop approach:



\- Sensitive customer emails require review.

\- Email drafts are not automatically sent.

\- Scope changes require approval.

\- Project proposals remain pending until approved.

\- Retrieved documentation is used as supporting information and should be checked before important decisions.



\## 8. Current Implementation Limitations



\- The current workflows rely substantially on deterministic Python logic and local retrieval.

\- Claude is not integrated into the current implementation.

\- Gemini integration was previously attempted but was limited by API quota.

\- The system is a prototype and has not been validated in a production environment.

\- Retrieval and classification evaluations use limited fixed datasets.

\- Automatic email sending and production-grade monitoring are not implemented.



\## 9. Future Improvements



Potential improvements include:



\- Integrating Claude as the central reasoning model.

\- Improving retrieval ranking and answer grounding.

\- Expanding evaluation datasets.

\- Implementing robust feedback-based learning.

\- Completing automatic sending safeguards and quality monitoring.

\- Improving estimation accuracy and approval workflows.

\- Adding production monitoring, logging and error recovery.



\## Conclusion



The project demonstrates three connected consulting workflows using modular Python components, document retrieval, structured processing and human approval controls. The current implementation provides a working prototype and a foundation for future AI-powered improvements.

