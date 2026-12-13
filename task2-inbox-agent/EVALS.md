# Task 2 – Inbox Agent Evaluation Report

## 1. Evaluation Overview

The Inbox Agent was evaluated using a dataset of 50 synthetic customer-support emails. The evaluation covered email classification, documentation retrieval, reply drafting, human-review safeguards, and approval-streak behavior.

The evaluation cases are stored in `evals/cases.json`.

## 2. Email Classification Evaluation

**Dataset:** 20 labelled evaluation cases.

**Method:** Local deterministic rule-based classifier.

| Metric | Result |
|---|---:|
| Total evaluation cases | 20 |
| Correct classifications | 20 |
| Incorrect classifications | 0 |
| Category accuracy | 100% |

The initial evaluation achieved 17/20 (85%). Three classification rules were refined after inspecting the original email content. The updated classifier achieved 20/20 on the same evaluation cases.

The results are recorded in `evals/run1_results.txt`.

**Limitation:** The evaluation uses a small labelled dataset. The result does not establish 100% accuracy on unseen emails.

## 3. Reply Drafting Evaluation

The reply workflow was tested against 50 generated drafts.

| Check | Result |
|---|---|
| All 50 drafts present | PASS |
| No empty drafts | PASS |
| Documentation retrieved | PASS |
| Knowledge sources present | PASS |
| No emails sent | PASS |
| Sensitive emails flagged for review | PASS |

**Result:** 6/6 workflow checks passed.

Detailed results are stored in `evals/reply_evaluation.txt`.

These checks validate workflow completeness and safety. They do not independently establish the factual correctness or helpfulness of every generated reply.

## 4. Human Review and Approval Safety

The review workflow was tested with approval, editing, rejection, and skip actions.

The approval-streak logic was tested separately:

| Scenario | Expected result | Actual result |
|---|---|---|
| 19 unchanged approvals | Not eligible | PASS |
| 20 unchanged approvals | Eligible | PASS |
| An edited approval | Reset streak | PASS |

Sensitive categories are excluded from auto-send eligibility.

**Important:** The current implementation calculates eligibility only. It does not automatically send emails.

## 5. Model and Implementation Details

The current Task 2 classifier and reply drafter use deterministic local rules and templates. Documentation is retrieved through the Task 1 Knowledge Brain API.

The current Task 2 workflow is not Claude-powered or LLM-generated. This is an implementation limitation relative to the assignment's Claude-central requirement.

## 6. Evaluation Limitations and Future Improvements

- Expand the labelled evaluation dataset beyond 20 cases.
- Evaluate classification on previously unseen emails.
- Measure precision, recall, and F1-score for each category.
- Introduce human scoring for reply correctness, relevance, and tone.
- Compare model-generated replies against the current templates.
- Test retrieval relevance rather than