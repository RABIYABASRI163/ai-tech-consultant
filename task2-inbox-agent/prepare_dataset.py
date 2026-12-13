
import json
from pathlib import Path

from email_parser import parse_emails


BASE_DIR = Path(__file__).resolve().parent
OUTPUT_FILE = BASE_DIR / "data" / "emails.json"


def prepare_dataset():
    emails = parse_emails()

    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)

    with open(OUTPUT_FILE, "w", encoding="utf-8") as file:
        json.dump(emails, file, indent=4, ensure_ascii=False)

    print("Dataset preparation completed.")
    print("Total emails:", len(emails))
    print("Saved to:", OUTPUT_FILE)


if __name__ == "__main__":
    prepare_dataset()
