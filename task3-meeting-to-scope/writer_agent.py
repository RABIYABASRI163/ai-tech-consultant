
import json
from pathlib import Path

from jsonschema import validate


BASE_DIR = Path(__file__).resolve().parent
SCHEMA_PATH = BASE_DIR / "schemas" / "writer_schema.json"
APPROVAL_PATH = BASE_DIR / "approval.json"


def load_approval():
    if not APPROVAL_PATH.exists():
        return {"approval_status": "PENDING"}

    with open(APPROVAL_PATH, "r", encoding="utf-8") as file:
        return json.load(file)


def generate_proposal(requirements, estimates, diff_results):

    approval = load_approval()
    approval_status = approval.get("approval_status", "PENDING")

    status = (
        "APPROVED"
        if approval_status == "APPROVED"
        else "PENDING_APPROVAL"
    )

    changes = diff_results.get("changes", [])

    excluded_features = []
    included_features = []

    for change in changes:
        feature = change.get("updated_requirement", "")

        if not feature:
            continue

        if change.get("requires_human_approval", False):
            excluded_features.append(feature)
        else:
            included_features.append(feature)

    # Keep only unique features.
    included_features = list(dict.fromkeys(included_features))
    excluded_features = list(dict.fromkeys(excluded_features))

    # If approval is pending, do not include scope-changing requests.
    if status != "APPROVED":
        included_features = [
            feature for feature in included_features
            if feature not in excluded_features
        ]

    estimate_items = estimates.get("estimates", [])

    if "total_estimated_hours" in estimates:
        total_hours = estimates["total_estimated_hours"]
    else:
        values = [
            item.get("total_estimated_hours")
            for item in estimate_items
        ]

        total_hours = (
            sum(values)
            if values and all(value is not None for value in values)
            else None
        )

    assumptions = [
        "Estimates are preliminary planning assumptions.",
        "Final effort requires technical review.",
        "Features requiring clarification must be confirmed by the client.",
        "Additional scope requires explicit human approval."
    ]

    pending_confirmations = []

    for change in changes:
        if change.get("requires_human_approval"):
            pending_confirmations.append(
                change.get("updated_requirement", "")
            )

    if any(
        item.get("estimate_status") == "NEEDS_CLARIFICATION"
        for item in estimate_items
    ):
        pending_confirmations.append(
            "Clarify requirements before finalizing development estimates."
        )

    result = {
        "proposal_title": "Business Directory Platform - Project Proposal",
        "project_summary": (
            "Proposal for developing a responsive business directory "
            "platform based on the requirements collected during "
            "the client meetings."
        ),
        "included_features": included_features,
        "excluded_features": excluded_features,
        "estimated_hours": total_hours,
        "assumptions": assumptions,
        "pending_confirmations": list(dict.fromkeys(
            item for item in pending_confirmations if item
        )),
        "approval_status": status
    }

    with open(SCHEMA_PATH, "r", encoding="utf-8") as file:
        schema = json.load(file)

    validate(instance=result, schema=schema)

    return result


if __name__ == "__main__":

    sample_requirements = [
        "Build a responsive business directory website.",
        "Allow businesses to claim and manage listings."
    ]

    sample_estimates = {
        "total_estimated_hours": 44,
        "estimate_status": "TENTATIVE"
    }

    sample_diff = {
        "changes": [
            {
                "requirement_id": "REQ-003",
                "change_type": "ADDED",
                "original_requirement": None,
                "updated_requirement": "Add Android and iOS mobile applications.",
                "reason": "New mobile application request.",
                "scope_impact": "OUT_OF_SCOPE",
                "requires_human_approval": True
            },
            {
                "requirement_id": "REQ-004",
                "change_type": "ADDED",
                "original_requirement": None,
                "updated_requirement": "Add monthly and annual subscription payments.",
                "reason": "New payment functionality.",
                "scope_impact": "OUT_OF_SCOPE",
                "requires_human_approval": True
            }
        ]
    }

    result = generate_proposal(
        sample_requirements,
        sample_estimates,
        sample_diff
    )

    print("\nPROPOSAL WRITER AGENT RESULT\n")
    print(json.dumps(result, indent=2, ensure_ascii=False))
