\# AI Usage Log



\## Project: AI Tech Consultant



This document records how AI assistance and model-based tools were used during development.



\## 1. Task 1 – Knowledge Brain



\*\*AI and tools used:\*\*

\- Sentence Transformers (`all-MiniLM-L6-v2`) for local text embeddings.

\- AI assistance for implementation planning, debugging, and code refinement.



\*\*Implementation:\*\*

\- Crawled and processed support documentation.

\- Generated searchable chunks and local embeddings.

\- Implemented semantic retrieval using cosine similarity.

\- Added duplicate-article and link-only chunk filtering.

\- Exposed retrieval through a FastAPI endpoint.



\*\*Evaluation and improvement:\*\*

\- Initial Hit@1: 6/20.

\- Initial Hit@5: 13/20.

\- Improved Hit@1: 11/20.

\- Improved Hit@5: 15/20.

\- Repeated evaluation produced the same improved scores.



\## 2. Task 2 – Inbox Agent



\*\*AI assistance used:\*\*

\- AI assistance for architecture, implementation, debugging, and evaluation design.



\*\*Implementation:\*\*

\- Created 50 synthetic support-email examples.

\- Implemented deterministic rule-based email classification.

\- Created category-specific reply templates.

\- Integrated documentation retrieval through the Task 1 API.

\- Implemented human review and feedback storage.

\- Added approval-streak eligibility tracking.



\*\*Evaluation:\*\*

\- Classification: 20/20 labelled cases passed.

\- Reply workflow: 6/6 validation checks passed.



\*\*Limitation:\*\*

The current classifier and reply drafter use deterministic local logic. They are not Claude-generated or LLM-powered.



\## 3. Task 3 – Meeting to Scope of Work



\*\*AI assistance used:\*\*

\- AI assistance for workflow design, code refinement, debugging, and evaluation planning.

\- Gemini API was used during earlier development for requirement extraction.



\*\*Implementation:\*\*

\- Built requirement extraction and clarification workflows.

\- Integrated the Knowledge Brain for documentation checks.

\- Added estimation and scope-difference components.

\- Generated proposal and scope outputs.

\- Added a human approval mechanism.



\*\*Limitation:\*\*

Some components use deterministic local logic. Knowledge-check results require human verification. Meeting transcripts are prepared examples, not actual recorded client meetings.



\## 4. Development Challenges



\- Gemini free-tier API quota limitations.

\- Improving semantic retrieval relevance.

\- Filtering duplicate and link-only chunks.

\- Handling ambiguous and mixed-category support emails.

\- Maintaining human review for sensitive actions.

\- Integrating multiple workflows.



\## 5. Responsible AI and Safety



\- No automatic customer emails are sent.

\- Sensitive support requests require human review.

\- Proposal approval is required before finalization.

\- Evaluation results are reported with their limitations.

\- Synthetic examples are identified as synthetic.

\- Model capabilities are not claimed where deterministic logic is used.



\## 6. Future Improvements



\- Integrate Claude as the central model across the required workflows.

\- Expand evaluation datasets.

\- Compare model-based and deterministic approaches.

\- Improve retrieval relevance and reply factual accuracy.

\- Add monitoring and regression testing.





