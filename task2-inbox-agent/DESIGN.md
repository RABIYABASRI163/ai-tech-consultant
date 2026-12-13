# Task 2 – Inbox Agent Design Document

## 1. Overview

The Inbox Agent automates the initial processing of customer-support emails. It classifies incoming messages, retrieves relevant support documentation, prepares draft replies, and routes sensitive cases to human reviewers.

The system is designed to reduce repetitive support work while keeping humans responsible for sensitive decisions and outgoing communication.

The current implementation uses deterministic local classification rules and reply templates, together with documentation retrieval from Task 1.

## 2. Architecture

The workflow consists of five main stages:

1. Email parsing and dataset preparation.
2. Email classification.
3. Documentation retrieval.
4. Reply drafting.
5. Human review and feedback.

### Architecture Flow

Email Dataset → Email Parser → Classification Agent → Reply Drafter → Knowledge Brain API → Draft Replies → Human Review → Feedback Storage

The approval-streak component tracks unchanged human approvals and calculates auto-send eligibility. Actual automatic sending is not implemented.

## 3. Components

### 3.1 Email Parser

**Files:** `email_parser.py`, `prepare_dataset.py`

Responsibilities:
- Read the prepared email dataset.
- Extract email IDs, subjects, and message bodies.
- Convert raw email text into structured JSON.
- Save the dataset to `data/emails.json`.

### 3.2 Classification Agent

**File:** `classifier_agent.py`

Responsibilities:
- Identify the primary category of each email.
- Assign priority and sentiment.
- Determine whether human review is required.
- Provide a reason for human review.
- Validate results against `schemas/classification_schema.json`.

Supported categories include billing, refunds, technical issues, account access, account security, privacy requests, feature requests, and general support questions.

The current classifier uses deterministic keyword and phrase rules rather than a language model.

### 3.3 Reply Drafter

**File:** `reply_drafter.py`

Responsibilities:
- Read emails and their classification results.
- Query the Task 1 Knowledge Brain API.
- Retrieve relevant documentation.
- Prepare a draft reply using category-specific templates.
- Attach documentation source references.
- Flag sensitive or unsupported cases for human review.
- Save generated drafts to `data/draft_replies.json`.

The reply drafter does not send emails.

### 3.4 Human Review Agent

**File:** `review_agent.py`

Responsibilities:
- Display draft replies for review.
- Support approval, editing, rejection, and skipping.
- Save review decisions.
- Store approved and edited replies as feedback examples.
- Preserve review history.

The current feedback mechanism stores approved examples for future category-specific reuse. It is a basic feedback mechanism, not a trained machine-learning model.

### 3.5 Approval-Streak Safety

The review agent tracks consecutive unchanged approvals by category.

The eligibility rule requires 20 consecutive unchanged approvals with documentation sources. Edits, rejections, missing sources, and sensitive categories prevent eligibility or reset the streak.

The current implementation only calculates eligibility. No automatic email transmission is performed.

## 4. Data Storage

| File | Purpose |
|---|---|
| `emails.txt` | Synthetic raw email dataset |
| `data/emails.json` | Structured email records |
| `data/classified_emails.json` | Classification results |
| `data/draft_replies.json` | Generated draft replies |
| `data/review_decisions.json` | Human review decisions |
| `data/review_feedback.json` | Approved and edited feedback |
| `data/approval_streaks.json` | Approval streak state, when generated |
| `schemas/classification_schema.json` | Classification output validation |

## 5. Human-in-the-Loop Design

Human review is required for sensitive requests and cases that need additional investigation.

Examples include:
- Refunds and billing disputes.
- Privacy and data-export requests.
- Account security and access problems.
- Complaints and unclear requests.

Reviewers can approve, edit, reject, or skip drafts.

No email is automatically sent by the current implementation.

## 6. Error Handling and Safety

The workflow includes:
- JSON schema validation.
- Documentation retrieval checks.
- Human-review flags.
- Persistent review decisions.
- Approval-streak tracking.
- No automatic sending of unapproved drafts.

If documentation is unavailable, the system should not treat an unsupported reply as verified.

## 7. Evaluation Summary

The current evaluation produced the following results:

- 50 synthetic emails processed.
- 20/20 labelled classification cases passed.
- 50/50 drafts contained documentation sources.
- 6/6 reply-workflow validation checks passed.
- Approval-streak tests passed at 19 and 20 approvals and after an edit.

See `EVALS.md` for detailed evaluation results.

## 8. Limitations and Future Improvements

- Replace deterministic rules with the assignment's required Claude-powered classification and drafting workflow.
- Expand evaluation coverage using unseen customer emails.
- Measure category-level precision, recall, and F1-score.
- Evaluate the factual accuracy and helpfulness of draft replies.
- Improve feedback learning beyond storing and reusing approved examples.
- Add quality monitoring and regression tests.
- Implement email sending only after a separately tested and approved safety mechanism.

## 9. Conclusion

The Inbox Agent demonstrates an end-to-end support-email processing workflow with classification, documentation retrieval, draft preparation, human review, and approval safety tracking.

The current version is a local prototype. Model integration, broader evaluation, and production-grade email delivery remain future improvements.