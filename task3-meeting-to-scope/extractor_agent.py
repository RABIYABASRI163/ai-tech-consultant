
import json
import re
from pathlib import Path

from gemini_client import generate_text


BASE_DIR = Path(__file__).resolve().parent
SCHEMA_PATH = BASE_DIR / "schemas" / "extractor_schema.json"


def extract_requirements(transcript, meeting_number):
    schema = json.loads(
        SCHEMA_PATH.read_text(encoding="utf-8")
    )

    prompt = f"""
You are an expert business analyst.

Extract project requirements from this client meeting transcript.

RULES:
1. Extract only requirements actually discussed.
2. Never invent features or assumptions.
3. Preserve the exact client sentence in client_quote.
4. Assign unique requirement IDs such as REQ-M1-001.
5. Use the meeting number provided.
6. Mark unclear requirements for clarification.
7. Use NOT_STATED if priority was not explicitly stated.
8. Confidence must be between 0 and 1.
9. Return only valid JSON matching this schema:

{json.dumps(schema, indent=2)}

MEETING NUMBER:
{meeting_number}

TRANSCRIPT:
{transcript}
"""

    response = generate_text(prompt)

    # Remove Markdown code fences if Gemini returns them
    response = response.strip()
    response = re.sub(r"^```(?:json)?\s*", "", response)
    response = re.sub(r"\s*```$", "", response)

    result = json.loads(response)

    if not isinstance(result, dict):
        raise ValueError("Invalid output: expected JSON object")

    if not isinstance(result.get("requirements"), list):
        raise ValueError("Missing requirements array")

    for requirement in result["requirements"]:
        if requirement["meeting_number"] != meeting_number:
            raise ValueError("Incorrect meeting number")

    return result


if __name__ == "__main__":
    transcript_path = BASE_DIR / "transcripts" / "meeting1.txt"

    transcript = transcript_path.read_text(encoding="utf-8")

    output = extract_requirements(transcript, 1)

    print("\nEXTRACTOR OUTPUT\n")
    print(json.dumps(output, indent=4))

    output_path = BASE_DIR / "extracted_requirements.json"

    output_path.write_text(
        json.dumps(output, indent=4),
        encoding="utf-8"
    )

    print(f"\nSaved output to: {output_path}")
