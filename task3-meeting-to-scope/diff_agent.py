
import json
from pathlib import Path
from difflib import SequenceMatcher

from jsonschema import validate


BASE_DIR = Path(__file__).resolve().parent
SCHEMA_PATH = BASE_DIR / "schemas" / "diff_schema.json"

ALLOWED_IMPACTS = [
    "IN_SCOPE",
    "OUT_OF_SCOPE",
    "ADDITIONAL_COST",
    "NEEDS_APPROVAL",
    "NO_IMPACT"
]

ALLOWED_CHANGES = [
    "ADDED",
    "CHANGED",
    "REMOVED",
    "UNCHANGED",
    "NEEDS_REVIEW"
]


def compare_requirements(original_requirements, updated_requirements):
    original_by_id = {
        item["requirement_id"]: item
        for item in original_requirements
    }

    updated_by_id = {
        item["requirement_id"]: item
        for item in updated_requirements
    }

    changes = []

    for requirement_id, updated in updated_by_id.items():
        original = original_by_id.get(requirement_id)

        if original is None:
            changes.append({
                "requirement_id": requirement_id,
                "change_type": "ADDED",
                "original_requirement": "",
                "updated_requirement": updated["description"],
                "reason": "Requirement appears in the updated meetings only.",
                "scope_impact": "NEEDS_APPROVAL",
                "requires_human_approval": True
            })
            continue

        old_description = original["description"].strip()
        new_description = updated["description"].strip()

        similarity = SequenceMatcher(
            None,
            old_description.lower(),
            new_description.lower()
        ).ratio()

        if old_description.lower() == new_description.lower():
            change_type = "UNCHANGED"
            impact = "NO_IMPACT"
            approval = False
            reason = "Requirement description is unchanged."

        elif similarity >= 0.75:
            change_type = "CHANGED"
            impact = "NEEDS_APPROVAL"
            approval = True
            reason = (
                "Requirement wording changed. "
                "Human review is required to confirm the scope impact."
            )

        else:
            change_type = "NEEDS_REVIEW"
            impact = "NEEDS_APPROVAL"
            approval = True
            reason = (
                "Requirement differs significantly. "
                "Human review is required."
            )

        changes.append({
            "requirement_id": requirement_id,
            "change_type": change_type,
            "original_requirement": old_description,
            "updated_requirement": new_description,
            "reason": reason,
            "scope_impact": impact,
            "requires_human_approval": approval
        })

    for requirement_id, original in original_by_id.items():
        if requirement_id not in updated_by_id:
            changes.append({
                "requirement_id": requirement_id,
                "change_type": "REMOVED",
                "original_requirement": original["description"],
                "updated_requirement": "",
                "reason": "Requirement is missing from updated meetings.",
                "scope_impact": "NEEDS_APPROVAL",
                "requires_human_approval": True
            })

    result = {"changes": changes}

    with open(SCHEMA_PATH, "r", encoding="utf-8") as file:
        schema = json.load(file)

    validate(instance=result, schema=schema)

    return result


if __name__ == "__main__":
    original = [
        {
            "requirement_id": "REQ-001",
            "description": "Build a responsive business directory website."
        },
        {
            "requirement_id": "REQ-002",
            "description": "Allow businesses to claim and manage listings."
        }
    ]

    updated = [
        {
            "requirement_id": "REQ-001",
            "description": "Build a responsive business directory website."
        },
        {
            "requirement_id": "REQ-002",
            "description": "Allow businesses to claim and manage listings."
        },
        {
            "requirement_id": "REQ-003",
            "description": "Add mobile applications for Android and iOS."
        },
        {
            "requirement_id": "REQ-004",
            "description": "Add monthly and annual subscription payments."
        }
    ]

    result = compare_requirements(original, updated)

    print("\nDIFF AGENT RESULT\n")
    print(json.dumps(result, indent=2, ensure_ascii=False))
    print("\nSCHEMA VALIDATION: PASSED")
