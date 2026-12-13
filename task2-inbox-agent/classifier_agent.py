
import json
import re
from pathlib import Path

from jsonschema import validate

BASE_DIR = Path(__file__).resolve().parent

EMAILS_FILE = BASE_DIR / "data" / "emails.json"
SCHEMA_FILE = BASE_DIR / "schemas" / "classification_schema.json"
OUTPUT_FILE = BASE_DIR / "data" / "classified_emails.json"


def classify_email(email):
    subject = email.get("subject", "").lower()
    body = email.get("body", "").lower()
    text = subject + " " + body

    category = "OTHER"
    priority = "MEDIUM"
    sentiment = "NEUTRAL"
    human_review = False
    review_reason = ""

    # Empty or incomplete messages
    if not body.strip() or len(re.findall(r"\w+", body)) < 3:
        category = "UNCLEAR"
        priority = "HIGH"
        human_review = True
        review_reason = "Email contains insufficient information."

    # Unclear account problems
    elif any(phrase in text for phrase in [
        "something is wrong",
        "not sure what happened",
        "having an issue but",
        "need help with my account",
        "there is a problem with my account",
        "facing a problem with my account",
        "something is not working correctly"
    ]):
        category = "UNCLEAR"
        human_review = True
        review_reason = "Insufficient details to identify the exact account issue."

    # Spam and phishing / credential theft
    elif any(word in text for word in [
        "phishing",
        "suspicious verification",
        "password immediately",
        "click this link",
        "share your password",
        "send me your password",
        "reveal your password",
        "password over email",
        "external link to avoid suspension",
        "enter my account password through an external link",
        "account password through an external link",
        "claiming to be from your company",
        "avoid suspension"
    ]):
        category = "ACCOUNT_SECURITY"
        priority = "URGENT"
        human_review = True
        review_reason = "Potential phishing or credential theft requires immediate investigation."

    # Privacy requests and personal information
    elif any(word in text for word in [
        "gdpr",
        "delete my personal data",
        "permanently delete",
        "data deletion",
        "registered email address",
        "contact number",
        "another business owner's information",
        "personal information",
        "private information"
    ]):
        category = "PRIVACY_REQUEST"
        priority = "HIGH"
        human_review = True
        review_reason = "Privacy request requires human review and verification."

    # Data export
    elif any(word in text for word in [
        "export my data",
        "copy of all our business information",
        "download everything",
        "export process",
        "data export",
        "uploaded files and enquiry records"
    ]):
        category = "DATA_EXPORT"
        human_review = True
        review_reason = "Data export requires verification and review."

    # Refund
    elif any(word in text for word in [
        "refund",
        "money back",
        "disputed payment"
    ]):
        category = "REFUND"
        human_review = True
        review_reason = "Refund eligibility requires human review."

    # Account security and permissions
    elif any(word in text for word in [
        "unknown device",
        "unauthorized access",
        "hacked",
        "security alert",
        "permissions",
        "limited-access",
        "administrator settings",
        "access control",
        "more information than expected"
    ]):
        category = "ACCOUNT_SECURITY"
        priority = "HIGH"
        human_review = True
        review_reason = "Account permissions or security issue requires investigation."

    # Account access and team access
    elif any(word in text for word in [
        "unable to log in",
        "cannot log in",
        "can't log in",
        "account access",
        "password",
        "login",
        "entrar en mi cuenta",
        "no puedo entrar en mi cuenta",
        "add two new employees",
        "dashboard access",
        "team access"
    ]):
        category = "ACCOUNT_ACCESS"
        priority = "HIGH"
        human_review = True
        review_reason = "Account or team access requires investigation."

    # Billing
    elif any(word in text for word in [
        "invoice",
        "billing",
        "charged twice",
        "subscription charge",
        "payment",
        "bill",
        "amount is different",
        "price of my subscription",
        "importe diferente",
        "cobro",
        "factura"
    ]):
        category = "BILLING"
        human_review = True
        review_reason = "Billing issue requires account verification."

    # Cancellation
    elif any(word in text for word in [
        "cancel",
        "stop my renewal",
        "close my account"
    ]):
        category = "CANCELLATION"
        human_review = True
        review_reason = "Cancellation requires confirmation."

    # Technical issues
    elif any(word in text for word in [
        "error",
        "not working",
        "unable to submit",
        "uploading",
        "slow",
        "loading",
        "outage",
        "api request",
        "search returning",
        "no businesses found",
        "search function",
        "not visible",
        "changes are still not visible",
        "old phone number",
        "incorrect business address"
    ]):
        category = "TECHNICAL_ISSUE"
        priority = "HIGH"
        human_review = True
        review_reason = "Technical issue requires investigation."

    # Complaints
    elif any(word in text for word in [
        "disappointed",
        "complaint",
        "extremely",
        "still waiting",
        "angry"
    ]):
        category = "COMPLAINT"
        priority = "HIGH"
        sentiment = "NEGATIVE"
        human_review = True
        review_reason = "Customer complaint needs human attention."

    # Feature requests
    elif any(word in text for word in [
        "feature request",
        "would like an option",
        "can you build",
        "custom mobile application",
        "export enquiries",
        "export all enquiries",
        "planning to introduce"
    ]):
        category = "FEATURE_REQUEST"
        human_review = True
        review_reason = "Feature availability requires review."

    # Quote and pricing requests
    elif any(word in text for word in [
        "pricing",
        "quote",
        "discount",
        "cost"
    ]):
        category = "QUOTE_REQUEST"
        human_review = True
        review_reason = "Pricing details require confirmation."

    # New project
    elif any(word in text for word in [
        "new directory",
        "launch a directory",
        "new project",
        "business directory"
    ]):
        category = "NEW_PROJECT"
        human_review = True
        review_reason = "New project request needs sales review."

    # Follow-up
    elif any(word in text for word in [
        "following up",
        "any update",
        "haven't received",
        "previous issue"
    ]):
        category = "FOLLOW_UP"
        human_review = True
        review_reason = "Previous support interaction must be checked."

    # Product settings
    elif any(word in text for word in [
        "temporarily hide",
        "profile visibility",
        "change settings",
        "notification settings",
        "visibility from public search"
    ]):
        category = "PRODUCT_SETTING"

    # How-to questions
    elif any(word in text for word in [
        "how do i",
        "how can i",
        "guide me",
        "how to",
        "steps to"
    ]):
        category = "HOW_TO"

    # Off-topic
    elif any(word in text for word in [
        "laptop",
        "weather",
        "recipe"
    ]):
        category = "OFF_TOPIC"
        human_review = True
        review_reason = "Request is outside product support."

    # Sentiment detection
    if any(word in text for word in [
        "angry",
        "disappointed",
        "terrible",
        "extremely disappointed"
    ]):
        sentiment = "NEGATIVE"

    # Urgent messages always require human review
    if any(word in text for word in [
        "urgent",
        "immediately",
        "three days without access"
    ]):
        priority = "URGENT"
        human_review = True
        if not review_reason:
            review_reason = "Urgent request requires immediate human review."

    return {
        "email_id": email["email_id"],
        "category": category,
        "priority": priority,
        "sentiment": sentiment,
        "requires_human_review": human_review,
        "review_reason": review_reason
    }


def classify_all_emails():
    with open(EMAILS_FILE, "r", encoding="utf-8") as file:
        emails = json.load(file)

    with open(SCHEMA_FILE, "r", encoding="utf-8") as file:
        schema = json.load(file)

    results = []

    for email in emails:
        result = classify_email(email)
        validate(instance=result, schema=schema)
        results.append(result)

    with open(OUTPUT_FILE, "w", encoding="utf-8") as file:
        json.dump(results, file, indent=4, ensure_ascii=False)

    print("LOCAL CLASSIFICATION COMPLETED")
    print("Total emails:", len(results))
    print(
        "Human review required:",
        sum(item["requires_human_review"] for item in results)
    )
    print("Saved to:", OUTPUT_FILE)


if __name__ == "__main__":
    classify_all_emails()
