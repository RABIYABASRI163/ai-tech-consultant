
import json
from pathlib import Path

from jsonschema import validate


BASE_DIR = Path(__file__).resolve().parent

SCHEMA_PATH = BASE_DIR / "schemas" / "estimator_schema.json"


def estimate_hours(description):
    """
    Provide a preliminary rule-based estimate.
    These values are planning assumptions, not confirmed quotations.
    """

    text = description.lower()

    if any(word in text for word in [
        "payment", "subscription", "billing", "refund"
    ]):
        return 24

    if any(word in text for word in [
        "android", "ios", "mobile app"
    ]):
        return 40

    if any(word in text for word in [
        "notification", "email", "whatsapp"
    ]):
        return 12

    if any(word in text for word in [
        "search", "filter", "category", "location"
    ]):
        return 16

    if any(word in text for word in [
        "login", "registration", "password", "verification"
    ]):
        return 12

    if any(word in text for word in [
        "admin", "approval", "manage", "delete"
    ]):
        return 16

    return 12


def estimate_requirements(
    extracted_requirements,
    clarification_questions=None,
    knowledge_results=None
):
    clarification_questions = clarification_questions or []
    knowledge_results = knowledge_results or []

    question_ids = {
        item.get("related_requirement_id")
        for item in clarification_questions
    }

    knowledge_by_id = {
        item.get("requirement_id"): item
        for item in knowledge_results
    }

    estimates = []

    for requirement in extracted_requirements:
        requirement_id = requirement["requirement_id"]
        description = requirement["description"]

        knowledge = knowledge_by_id.get(requirement_id, {})

        needs_clarification = (
            requirement.get("clarification_required", False)
            or requirement_id in question_ids
        )

        needs_review = (
            knowledge.get("support_status") != "SUPPORTED"
        )

        hours = estimate_hours(description)

        if needs_clarification:
            status = "NEEDS_CLARIFICATION"
            task_hours = None
            total_hours = None
        else:
            status = "TENTATIVE"
            task_hours = hours
            total_hours = hours

        estimates.append({
            "requirement_id": requirement_id,
            "development_tasks": [
                {
                    "task": (
                        "Analyze, implement, test and document: "
                        + description
                    ),
                    "estimated_hours": task_hours,
                    "assumptions": [
                        "Preliminary rule-based estimate.",
                        "Actual effort depends on technical design."
                    ],
                    "dependencies": [
                        "Requirement clarification",
                        "Technical review"
                    ],
                    "client_confirmation_required": (
                        needs_clarification or needs_review
                    )
                }
            ],
            "total_estimated_hours": total_hours,
            "estimate_status": status
        })

    result = {"estimates": estimates}

    with open(SCHEMA_PATH, "r", encoding="utf-8") as file:
        schema = json.load(file)

    validate(instance=result, schema=schema)

    return result
