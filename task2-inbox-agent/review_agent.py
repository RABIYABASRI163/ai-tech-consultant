
import json
from pathlib import Path
from datetime import datetime, timezone

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"

DRAFTS_PATH = DATA_DIR / "draft_replies.json"
DECISIONS_PATH = DATA_DIR / "review_decisions.json"
FEEDBACK_PATH = DATA_DIR / "review_feedback.json"
STREAKS_PATH = DATA_DIR / "approval_streaks.json"

REQUIRED_APPROVALS = 20

SENSITIVE_CATEGORIES = {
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


def load_json(path, default):
    if path.exists():
        with open(path, "r", encoding="utf-8") as file:
            return json.load(file)
    return default


def save_json(path, data):
    with open(path, "w", encoding="utf-8") as file:
        json.dump(data, file, indent=4, ensure_ascii=False)


def update_approval_streak(category, action, unchanged, has_sources, streaks):
    """
    Track consecutive unchanged approvals by category.

    This only calculates eligibility. It never sends emails.
    """

    if category not in streaks:
        streaks[category] = {
            "consecutive_approvals": 0,
            "auto_send_eligible": False
        }

    record = streaks[category]

    safe_approval = (
        action == "A"
        and unchanged
        and has_sources
        and category not in SENSITIVE_CATEGORIES
    )

    if safe_approval:
        record["consecutive_approvals"] += 1
    else:
        record["consecutive_approvals"] = 0

    record["auto_send_eligible"] = (
        record["consecutive_approvals"] >= REQUIRED_APPROVALS
        and category not in SENSITIVE_CATEGORIES
    )

    return record


def review_drafts():
    drafts = load_json(DRAFTS_PATH, [])
    decisions = load_json(DECISIONS_PATH, [])
    feedback = load_json(FEEDBACK_PATH, [])
    streaks = load_json(STREAKS_PATH, {})

    if not drafts:
        print("No drafts found. Run reply_drafter.py first.")
        return

    completed_ids = {
        item["email_id"] for item in decisions
    }

    print("\nTASK 2 - HUMAN REVIEW AGENT")
    print("Total drafts:", len(drafts))
    print("Already reviewed:", len(completed_ids))
    print("\nA = Approve unchanged | E = Edit")
    print("R = Reject | S = Skip | Q = Quit\n")

    for draft in drafts:
        email_id = draft["email_id"]

        if email_id in completed_ids:
            continue

        category = draft["category"]
        original_reply = draft["draft_reply"]

        print("\n" + "=" * 65)
        print("Email ID:", email_id)
        print("Subject:", draft["subject"])
        print("Category:", category)
        print("Priority:", draft["priority"])
        print("Knowledge sources:", len(draft["knowledge_sources"]))
        print("Human review required:", draft["requires_human_review"])
        print("\nPROPOSED REPLY:\n")
        print(original_reply)

        action = input(
            "\nChoose A/E/R/S/Q: "
        ).strip().upper()

        if action == "Q":
            break

        if action == "S":
            continue

        if action not in {"A", "E", "R"}:
            print("Invalid choice. Email remains pending.")
            continue

        approved_reply = None
        unchanged = False

        if action == "E":
            print("\nEnter the corrected reply on one line:")
            edited_reply = input("> ").strip()

            if not edited_reply:
                print("Empty edit rejected. Email remains pending.")
                continue

            approved_reply = edited_reply
            status = "EDITED_APPROVED_NOT_SENT"

        elif action == "A":
            approved_reply = original_reply
            unchanged = True
            status = "APPROVED_NOT_SENT"

        else:
            status = "REJECTED"

        has_sources = bool(draft.get("knowledge_sources", []))

        streak_record = update_approval_streak(
            category,
            action,
            unchanged,
            has_sources,
            streaks
        )

        decision = {
            "email_id": email_id,
            "category": category,
            "action": action,
            "review_status": status,
            "reviewed_reply": approved_reply,
            "unchanged": unchanged,
            "knowledge_sources_present": has_sources,
            "consecutive_approvals": streak_record[
                "consecutive_approvals"
            ],
            "auto_send_eligible": streak_record[
                "auto_send_eligible"
            ],
            "reviewed_at": datetime.now(timezone.utc).isoformat(),
            "sent": False
        }

        decisions.append(decision)

        # Save decisions and streaks immediately.
        save_json(DECISIONS_PATH, decisions)
        save_json(STREAKS_PATH, streaks)

        # Save only human-approved replies as feedback.
        if action in {"A", "E"}:
            feedback.append({
                "email_id": email_id,
                "category": category,
                "original_draft": original_reply,
                "approved_reply": approved_reply,
                "was_edited": action == "E"
            })
            save_json(FEEDBACK_PATH, feedback)

        print("\nSaved:", status)
        print(
            "Consecutive unchanged approvals:",
            streak_record["consecutive_approvals"]
        )
        print(
            "Auto-send eligibility:",
            streak_record["auto_send_eligible"]
        )
        print("Email sent: No")

    eligible_categories = [
        category
        for category, record in streaks.items()
        if record.get("auto_send_eligible")
    ]

    print("\nREVIEW SESSION COMPLETED")
    print("Total decisions:", len(decisions))
    print("Feedback examples:", len(feedback))
    print("Categories eligible for simulated auto-send:", eligible_categories)
    print("Actual emails sent: 0")


if __name__ == "__main__":
    review_drafts()
