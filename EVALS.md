\# AI Tech Consultant — Evaluation Report



\## 1. Evaluation Overview



This document describes the evaluation approach and observed results for the three project workflows.



The evaluation focuses on:

\- Retrieval relevance.

\- Email classification accuracy.

\- Workflow completeness.

\- Scope change detection.

\- Human approval and safety.

\- Known limitations.



The current evaluations use fixed test datasets and should be treated as prototype results rather than production performance guarantees.



\## 2. Task 1 — Knowledge Brain Evaluation



\### Evaluation approach



The retrieval system was evaluated using 20 test questions with expected relevant support documentation.



Two metrics were used:



\- Hit@1: whether the expected article appears as the first result.

\- Hit@5: whether the expected article appears among the first five results.



\### Results



| Metric | Baseline | Latest |

|---|---:|---:|

| Hit@1 | 30% (6/20) | 55% (11/20) |

| Hit@5 | 65% (13/20) | 75% (15/20) |



\### Observations



The latest retrieval configuration improved Hit@1 by 25 percentage points and Hit@5 by 10 percentage points.



The system still misses some expected articles. Retrieval quality requires further improvement before production use.



\### Limitations



\- Evaluation uses only 20 fixed questions.

\- Similarity ranking does not guarantee factual correctness.

\- Retrieval results require human verification for important decisions.

\- No comprehensive generative answer-quality evaluation has been completed.



\## 3. Task 2 — Inbox Agent Evaluation



\### Dataset



The inbox workflow contains 50 synthetic customer support emails.



The classifier was evaluated using 20 manually labelled test cases.



\### Classification results



| Metric | Result |

|---|---:|

| Evaluation cases | 20 |

| Correct classifications | 20 |

| Incorrect classifications | 0 |

| Observed accuracy | 100% |



The result represents performance on this fixed evaluation set and does not establish generalization to unseen customer emails.



\### Workflow validation



The integrated run produced:



| Check | Observed result |

|---|---:|

| Emails processed | 50 |

| Draft replies created | 50 |

| Documentation retrieved | 50 |

| Human review required | 31 |

| Emails automatically sent | 0 |



\### Safety checks



\- Sensitive categories are flagged for human review.

\- Drafts are stored for review.

\- Automatic email sending is not implemented.

\- The approval-streak mechanism tracks eligibility but does not send messages.



\### Limitations



\- Classification uses deterministic local rules.

\- Reply drafting uses templates and retrieved documentation rather than Claude-generated responses.

\- Feedback reuse is basic and does not train a model.

\- The fixed evaluation dataset is small.



\## 4. Task 3 — Meeting to Scope Evaluation



\### Evaluation approach



The workflow was tested using prepared fictional meeting dialogue inputs and saved structured requirement data.



The workflow checks:

\- Requirement extraction output.

\- Clarification question generation.

\- Knowledge-check output availability.

\- Estimation workflow execution.

\- Scope change comparison.

\- Proposal generation and approval state.



\### Observed results



| Check | Result |

|---|---:|

| Requirements loaded | 38 |

| Clarification questions | 10 |

| Knowledge checks loaded | 38 |

| Scope changes processed | 38 |

| Proposal generated | Yes |

| Approval status | PENDING\_APPROVAL |



\### Scope change example



A business-name search requirement from an earlier meeting was removed after a later meeting superseded it.



The Diff Agent identified the removed requirement so it could be reviewed.



\### Safety validation



The generated proposal remains pending human approval. Changes are not automatically approved or communicated to the client.



\### Limitations



\- Meeting dialogues are prepared fictional inputs, not actual recorded client sessions.

\- Knowledge-check results require manual verification.

\- Estimates depend on requirement completeness and assumptions.

\- A complete independent accuracy evaluation of extraction and estimation has not been established.



\## 5. Cross-Workflow Evaluation



| Evaluation area | Current implementation |

|---|---|

| Document retrieval | Local embedding similarity |



