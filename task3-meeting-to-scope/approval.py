
import json
from pathlib import Path

APPROVAL_FILE = Path(__file__).parent / "approval.json"


def load_approval():
    if APPROVAL_FILE.exists():
        with open(APPROVAL_FILE, "r", encoding="utf-8") as file:
            return json.load(file)

    return {
        "approval_status": "PENDING",
        "approved_by": None,
        "approved_changes": [],
        "rejected_changes": []
    }


def save_approval(data):
    with open(APPROVAL_FILE, "w", encoding="utf-8") as file:
        json.dump(data, file, indent=2)


def review_changes(changes, decision, reviewer):
    if decision not in ["APPROVE", "REJECT"]:
        raise ValueError("Decision must be APPROVE or REJECT")

    data = load_approval()

    for change in changes:
        requirement_id = change["requirement_id"]

        if decision == "APPROVE":
            if requirement_id not in data["approved_changes"]:
                data["approved_changes"].append(requirement_id)

            if requirement_id in data["rejected_changes"]:
                data["rejected_changes"].remove(requirement_id)

        else:
            if requirement_id not in data["rejected_changes"]:
                data["rejected_changes"].append(requirement_id)

            if requirement_id in data["approved_changes"]:
                data["approved_changes"].remove(requirement_id)

    data["approved_by"] = reviewer

    if data["rejected_changes"]:
        data["approval_status"] = "REJECTED"
    elif data["approved_changes"]:
        data["approval_status"] = "APPROVED"
    else:
        data["approval_status"] = "PENDING"

    save_approval(data)

    return data
