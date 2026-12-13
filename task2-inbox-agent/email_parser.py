
import re
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent
EMAILS_FILE = BASE_DIR / "emails.txt"


def parse_emails():
    if not EMAILS_FILE.exists():
        raise FileNotFoundError(
            f"Email dataset not found: {EMAILS_FILE}"
        )

    content = EMAILS_FILE.read_text(encoding="utf-8")

    # Split emails using the separator line.
    blocks = re.split(r"(?m)^\s*---\s*$", content)

    emails = []

    for block in blocks:
        block = block.strip()

        if not block:
            continue

        lines = block.splitlines()

        email_id = lines[0].strip()

        type_match = re.search(
            r"(?m)^Type:\s*(.+)$", block
        )

        subject_match = re.search(
            r"(?m)^Subject:\s*(.*)$", block
        )

        if not type_match or not subject_match:
            print(f"Skipping invalid email block: {email_id}")
            continue

        email_type = type_match.group(1).strip()
        subject = subject_match.group(1).strip()

        # Extract everything after the Subject line.
        subject_end = subject_match.end()
        body = block[subject_end:].strip()

        emails.append({
            "email_id": email_id,
            "type": email_type,
            "subject": subject,
            "body": body
        })

    return emails


if __name__ == "__main__":
    emails = parse_emails()

    print("EMAIL PARSER RESULTS")
    print("====================")
    print("Total emails parsed:", len(emails))

    for email in emails:
        print(
            f"{email['email_id']} | "
            f"{email['type']} | "
            f"{email['subject']}"
        )

    empty_bodies = [
        email["email_id"]
        for email in emails
        if not email["body"]
    ]

    print("\nEmails with empty bodies:", empty_bodies)
