
import json
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent


def generate_questions(requirements_data):
    questions = []
    seen = set()

    for requirement in requirements_data.get("requirements", []):
        if not requirement.get("clarification_required", False):
            continue

        reason = requirement.get(
            "clarification_reason", ""
        ).strip()

        if not reason or reason.lower() in seen:
            continue

        seen.add(reason.lower())

        description = requirement.get("description", "")
        requirement_id = requirement.get("requirement_id", "UNKNOWN")

        questions.append({
            "question_id": f"Q-{len(questions) + 1:03d}",
            "related_requirement_id": requirement_id,
            "question": (
                f"Could you clarify the following detail: {reason}"
            ),
            "reason": (
                f"This information is needed to define the requirement "
                f"'{description}' accurately."
            ),
            "missing_information": reason
        })

    return {
        "clarification_questions": questions
    }


if __name__ == "__main__":
    input_path = BASE_DIR / "all_extracted_requirements.json"

    requirements_data = json.loads(
        input_path.read_text(encoding="utf-8")
    )

    output = generate_questions(requirements_data)

    output_path = BASE_DIR / "all_clarification_questions.json"

    output_path.write_text(
        json.dumps(output, indent=4),
        encoding="utf-8"
    )

    print("QUESTIONER OUTPUT")
    print(json.dumps(output, indent=4))
    print(f"\nSaved to: {output_path}")
