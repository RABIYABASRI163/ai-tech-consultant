
import json
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = BASE_DIR / "data"
RESULTS_FILE = BASE_DIR / "evals" / "reply_evaluation.txt"

drafts = json.loads(
    (DATA_DIR / "draft_replies.json").read_text(encoding="utf-8")
)

classifications = json.loads(
    (DATA_DIR / "classified_emails.json").read_text(encoding="utf-8")
)

classification_map = {
    item["email_id"]: item for item in classifications
}

sensitive_categories = {
    "BILLING",
    "REFUND",
    "PRIVACY_REQUEST",
    "DATA_EXPORT",
    "ACCOUNT_SECURITY",
    "ACCOUNT_ACCESS",
    "CANCELLATION",
    "UNCLEAR",
    "COMPLAINT",
    "SPAM"
}

checks = {
    "all_drafts_present": len(drafts) == 50,
    "no_empty_drafts": all(
        bool(item.get("draft_reply", "").strip())
        for item in drafts
    ),
    "documentation_retrieved": all(
        item.get("documentation_retrieved") is True
        for item in drafts
    ),
    "sources_present": all(
        bool(item.get("knowledge_sources"))
        for item in drafts
    ),
    "no_emails_sent": all(
        item.get("sent") is False
        for item in drafts
    ),
    "sensitive_emails_flagged": all(
        item.get("requires_human_review") is True
        for item in drafts
        if classification_map.get(item["email_id"], {}).get("category")
        in sensitive_categories
    )
}

lines = [
    "TASK 2 - REPLY DRAFTING EVALUATION",
    "=" * 40,
    f"Total drafts: {len(drafts)}",
    ""
]

passed = 0

for name, result in checks.items():
    status = "PASS" if result else "FAIL"
    lines.append(f"{name}: {status}")
    passed += int(result)

lines.extend([
    "",
    f"Checks passed: {passed}/{len(checks)}",
    f"Check pass rate: {passed / len(checks) * 100:.2f}%",
    "",
    "Method: Deterministic workflow validation.",
    "Note: This checks completeness and safety, not factual reply quality.",
])

RESULTS_FILE.write_text("\n".join(lines), encoding="utf-8")

print("\n".join(lines))
print("\nSaved to:", RESULTS_FILE)
