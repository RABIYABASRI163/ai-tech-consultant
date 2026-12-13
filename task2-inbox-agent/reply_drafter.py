
import json
from pathlib import Path

import requests


# --------------------------------------------------
# 1. FILE PATHS
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent

EMAILS_FILE = BASE_DIR / "data" / "emails.json"
CLASSIFIED_FILE = BASE_DIR / "data" / "classified_emails.json"
OUTPUT_FILE = BASE_DIR / "data" / "draft_replies.json"
FEEDBACK_FILE = BASE_DIR / "data" / "review_feedback.json"

KNOWLEDGE_API = "http://127.0.0.1:8000/search"


# --------------------------------------------------
# 2. CATEGORIES THAT ALWAYS REQUIRE HUMAN REVIEW
# --------------------------------------------------

HUMAN_REVIEW_CATEGORIES = {
    "BILLING",
    "REFUND",
    "PRIVACY_REQUEST",
    "DATA_EXPORT",
    "ACCOUNT_SECURITY",
    "ACCOUNT_ACCESS",
    "CANCELLATION",
    "UNCLEAR",
    "COMPLAINT",
    "SPAM",
}


# --------------------------------------------------
# 3. LOAD PREVIOUSLY APPROVED HUMAN FEEDBACK
# --------------------------------------------------

def load_approved_feedback(category):
    """
    Reuse a sufficiently detailed reply previously
    approved by a human for the same category.
    """

    if not FEEDBACK_FILE.exists():
        return None

    try:
        with open(FEEDBACK_FILE, "r", encoding="utf-8") as file:
            feedback = json.load(file)

        for item in reversed(feedback):

            if item.get("category") != category:
                continue

            approved_reply = item.get("approved_reply", "").strip()

            # Ignore very short or incomplete feedback.
            if len(approved_reply) >= 60:
                return approved_reply

    except (json.JSONDecodeError, OSError):
        print("Warning: Could not read feedback file.")

    return None


# --------------------------------------------------
# 4. RETRIEVE KNOWLEDGE BASE DOCUMENTATION
# --------------------------------------------------

def retrieve_documentation(question):

    try:
        response = requests.post(
            KNOWLEDGE_API,
            json={"question": question},
            timeout=30
        )

        response.raise_for_status()

        data = response.json()

        documents = data.get("results", [])

        cleaned_documents = []
        seen_sources = set()

        for document in documents:

            title = document.get("title", "")
            content = document.get("content", "")
            source = document.get("source", "")

            if not content.strip():
                continue

            if source in seen_sources:
                continue

            seen_sources.add(source)

            cleaned_documents.append({
                "title": title,
                "content": content,
                "source": source
            })

        return cleaned_documents[:5]

    except requests.RequestException as error:
        print(f"Knowledge API error: {error}")
        return []


# --------------------------------------------------
# 5. CREATE REPLY BASED ON CATEGORY
# --------------------------------------------------

def generate_template_reply(email, category, documents):

    customer_name = email.get("sender_name", "Customer")
    subject = email.get("subject", "")

    if category == "HOW_TO":

        return (
            f"Hello {customer_name},\n\n"
            "Thank you for contacting our support team.\n\n"
            "Please refer to the documentation links below "
            "for the relevant steps to resolve your query. "
            "Follow the instructions provided in the articles.\n\n"
            "If you still need assistance, please reply with "
            "the steps you have already tried.\n\n"
            "Regards,\nSupport Team"
        )

    elif category == "TECHNICAL_ISSUE":

        return (
            f"Hello {customer_name},\n\n"
            "Thank you for reporting this technical issue.\n\n"
            "We understand the inconvenience. Our support team "
            "needs to investigate the issue further.\n\n"
            "Please share the exact error message, the steps "
            "to reproduce the issue, and the approximate time "
            "when it occurred.\n\n"
            "Regards,\nTechnical Support Team"
        )

    elif category == "BILLING":

        return (
            f"Hello {customer_name},\n\n"
            "Thank you for contacting us regarding your billing query.\n\n"
            "We will need to verify the account and transaction "
            "details before providing an update.\n\n"
            "Please share the relevant invoice or transaction "
            "reference through the approved secure support channel. "
            "Do not send payment card details or passwords.\n\n"
            "Regards,\nBilling Support Team"
        )

    elif category == "REFUND":

        return (
            f"Hello {customer_name},\n\n"
            "Thank you for contacting us about your refund request.\n\n"
            "Your request requires review by our billing team. "
            "The team will verify the transaction details and "
            "applicable refund conditions before confirming the outcome.\n\n"
            "Regards,\nBilling Support Team"
        )

    elif category == "ACCOUNT_ACCESS":

        return (
            f"Hello {customer_name},\n\n"
            "Thank you for contacting us about account access.\n\n"
            "Our support team will review the issue and help "
            "you regain access through the appropriate verification process.\n\n"
            "For your security, please do not share your password "
            "or verification codes.\n\n"
            "Regards,\nAccount Support Team"
        )

    elif category == "ACCOUNT_SECURITY":

        return (
            f"Hello {customer_name},\n\n"
            "Thank you for reporting this account security concern.\n\n"
            "We are escalating this matter for a security review. "
            "Please do not share passwords, authentication codes, "
            "or other sensitive credentials by email.\n\n"
            "Regards,\nSecurity Support Team"
        )

    elif category == "PRIVACY_REQUEST":

        return (
            f"Hello {customer_name},\n\n"
            "Thank you for contacting us regarding your privacy request.\n\n"
            "This request requires identity verification and review "
            "by our privacy team before any action can be taken.\n\n"
            "Regards,\nPrivacy Support Team"
        )

    elif category == "DATA_EXPORT":

        return (
            f"Hello {customer_name},\n\n"
            "Thank you for requesting an export of your data.\n\n"
            "Our support team will review the request and verify "
            "the account owner's identity before proceeding.\n\n"
            "Regards,\nSupport Team"
        )

    elif category == "PRODUCT_SETTING":

        return (
            f"Hello {customer_name},\n\n"
            "Thank you for your question about product settings.\n\n"
            "Please review the relevant documentation links below "
            "for instructions on configuring the setting.\n\n"
            "If the issue continues, please share the setting name "
            "and the result you are trying to achieve.\n\n"
            "Regards,\nSupport Team"
        )

    elif category == "FEATURE_REQUEST":

        return (
            f"Hello {customer_name},\n\n"
            "Thank you for sharing your feature suggestion.\n\n"
            "We appreciate your feedback. We will record the request "
            "for review by the appropriate product team. "
            "This does not confirm that the feature will be implemented.\n\n"
            "Regards,\nProduct Support Team"
        )

    elif category == "QUOTE_REQUEST":

        return (
            f"Hello {customer_name},\n\n"
            "Thank you for your interest in our services.\n\n"
            "Our team will review your requirements and the details "
            "provided before preparing an appropriate quotation.\n\n"
            "Regards,\nSales Support Team"
        )

    elif category == "NEW_PROJECT":

        return (
            f"Hello {customer_name},\n\n"
            "Thank you for sharing your project requirements.\n\n"
            "Our team will review the information and contact you "
            "regarding the next steps.\n\n"
            "Regards,\nProject Support Team"
        )

    elif category == "FOLLOW_UP":

        return (
            f"Hello {customer_name},\n\n"
            "Thank you for following up.\n\n"
            "We understand that you are waiting for an update. "
            "Your request requires a review of its current status "
            "before we can provide a confirmed response.\n\n"
            "Regards,\nSupport Team"
        )

    elif category == "COMPLAINT":

        return (
            f"Hello {customer_name},\n\n"
            "We are sorry to hear about your experience.\n\n"
            "Thank you for bringing this matter to our attention. "
            "We are escalating your complaint for further review.\n\n"
            "Regards,\nCustomer Support Team"
        )

    elif category == "CANCELLATION":

        return (
            f"Hello {customer_name},\n\n"
            "Thank you for contacting us about cancellation.\n\n"
            "Our team will review your request and verify the "
            "account details and applicable cancellation conditions "
            "before confirming any changes.\n\n"
            "Regards,\nSupport Team"
        )

    elif category == "OFF_TOPIC":

        return (
            f"Hello {customer_name},\n\n"
            "Thank you for your message.\n\n"
            "Our support team primarily handles product and "
            "account-related queries. Please share any question "
            "related to our services if you need assistance.\n\n"
            "Regards,\nSupport Team"
        )

    else:

        return (
            f"Hello {customer_name},\n\n"
            "Thank you for contacting our support team.\n\n"
            "We need a little more information to understand "
            "your request correctly. Please provide additional "
            "details so that we can direct it to the right team.\n\n"
            "Regards,\nSupport Team"
        )


# --------------------------------------------------
# 6. CREATE ONE EMAIL DRAFT
# --------------------------------------------------

def create_draft(email, classification):

    email_id = email.get("email_id", "")
    category = classification.get("category", "OTHER")
    priority = classification.get("priority", "MEDIUM")

    question = (
        email.get("subject", "")
        + "\n"
        + email.get("body", "")
    )

    # Retrieve relevant Knowledge Brain documentation.
    documents = retrieve_documentation(question)

    knowledge_sources = []

    for document in documents:

        knowledge_sources.append({
            "title": document["title"],
            "source": document["source"]
        })

    # Generate a category-based draft.
    draft = generate_template_reply(
        email,
        category,
        documents
    )

    # Human-approved feedback reuse.
    learned_reply = load_approved_feedback(category)

    if learned_reply:
        draft = learned_reply

    # Human review conditions.
    requires_review = False

    if category in HUMAN_REVIEW_CATEGORIES:
        requires_review = True

    if priority == "URGENT":
        requires_review = True

    if not documents:
        requires_review = True

    if category in {"UNCLEAR", "OTHER"}:
        requires_review = True

    if not knowledge_sources:
        requires_review = True

    review_status = (
        "PENDING_REVIEW"
        if requires_review
        else "READY_FOR_HUMAN_REVIEW"
    )

    return {
        "email_id": email_id,
        "subject": email.get("subject", ""),
        "category": category,
        "priority": priority,
        "draft_reply": draft,
        "knowledge_sources": knowledge_sources,
        "documentation_retrieved": len(documents) > 0,
        "requires_human_review": requires_review,
        "review_status": review_status,
        "sent": False
    }


# --------------------------------------------------
# 7. RUN REPLY DRAFTER FOR ALL EMAILS
# --------------------------------------------------

def run_reply_drafter():

    if not EMAILS_FILE.exists():
        print("Email dataset not found.")
        return

    if not CLASSIFIED_FILE.exists():
        print("Classified email dataset not found.")
        return

    with open(EMAILS_FILE, "r", encoding="utf-8") as file:
        emails = json.load(file)

    with open(CLASSIFIED_FILE, "r", encoding="utf-8") as file:
        classifications = json.load(file)

    classification_map = {
        item["email_id"]: item
        for item in classifications
    }

    drafts = []

    for email in emails:

        email_id = email.get("email_id")

        classification = classification_map.get(email_id)

        if not classification:
            print(f"Skipping {email_id}: classification missing.")
            continue

        draft = create_draft(email, classification)

        drafts.append(draft)

        print(
            f"Draft created: {email_id} | "
            f"Category: {draft['category']} | "
            f"Human review: {draft['requires_human_review']}"
        )

    with open(OUTPUT_FILE, "w", encoding="utf-8") as file:
        json.dump(drafts, file, indent=4, ensure_ascii=False)

    total = len(drafts)

    human_review = sum(
        1 for draft in drafts
        if draft["requires_human_review"]
    )

    documentation_count = sum(
        1 for draft in drafts
        if draft["documentation_retrieved"]
    )

    sent_count = sum(
        1 for draft in drafts
        if draft["sent"]
    )

    print("\nREPLY DRAFTING COMPLETED")
    print("------------------------")
    print("Total drafts:", total)
    print("Human review required:", human_review)
    print("Documentation retrieved:", documentation_count)
    print("Emails sent:", sent_count)
    print("Output:", OUTPUT_FILE)


# --------------------------------------------------
# 8. ENTRY POINT
# --------------------------------------------------

if __name__ == "__main__":
    run_reply_drafter()
