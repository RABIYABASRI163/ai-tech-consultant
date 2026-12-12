
import json
import re
import requests

from gemini_client import generate_text


API_URL = "http://127.0.0.1:8000/search"


def classify_requirement(requirement, relevant_docs):
    """
    Use Gemini to evaluate a requirement against retrieved documentation.
    """

    if not relevant_docs:
        return {
            "support_status": "UNKNOWN",
            "custom_development_may_be_required": "UNKNOWN",
            "additional_information_needed": True,
            "review_note": "No relevant documentation was retrieved."
        }

    evidence = [
        {
            "title": doc["title"],
            "content": doc["content"],
            "citation": doc["citation"]
        }
        for doc in relevant_docs
    ]

    prompt = f"""
You are a Knowledge Checker agent for Brilliant Directories.

Your job is to check whether a client's requirement is supported
by the supplied product documentation.

CLIENT REQUIREMENT:
{requirement}

RETRIEVED DOCUMENTATION:
{json.dumps(evidence, indent=2)}

Follow these rules carefully:

1. SUPPORTED:
   Use only when documentation clearly confirms the requested feature.

2. NOT_SUPPORTED:
   Use only when documentation clearly establishes that the
   requested feature is unavailable.

3. NEEDS_REVIEW:
   Use when documentation is incomplete, indirect, or ambiguous.

4. UNKNOWN:
   Use when there is insufficient evidence to make a decision.

5. Never invent product features or documentation.

6. Never invent citations. Use only the supplied source URLs.

7. If custom development cannot be established, return "UNKNOWN".

8. Set additional_information_needed to true when clarification
   or human review is necessary.

Return ONLY valid JSON with this exact structure:

{{
    "support_status": "SUPPORTED",
    "custom_development_may_be_required": "UNKNOWN",
    "additional_information_needed": false,
    "review_note": "Explanation based on the supplied evidence."
}}
"""

    try:
        response = generate_text(prompt)

        # Remove Markdown code fences if Gemini includes them.
        response = re.sub(
            r"^```(?:json)?\s*|\s*```$",
            "",
            response.strip(),
            flags=re.IGNORECASE
        )

        result = json.loads(response)

        allowed_statuses = {
            "SUPPORTED",
            "NOT_SUPPORTED",
            "NEEDS_REVIEW",
            "UNKNOWN"
        }

        if result.get("support_status") not in allowed_statuses:
            raise ValueError("Invalid support status returned by Gemini.")

        custom_status = result.get(
            "custom_development_may_be_required"
        )

        if custom_status not in ("UNKNOWN", True, False):
            raise ValueError("Invalid custom development status.")

        if not isinstance(
            result.get("additional_information_needed"), bool
        ):
            raise ValueError("Invalid additional information value.")

        if not isinstance(result.get("review_note"), str):
            raise ValueError("Invalid review note.")

        return result

    except Exception as error:
        return {
            "support_status": "UNKNOWN",
            "custom_development_may_be_required": "UNKNOWN",
            "additional_information_needed": True,
            "review_note": f"Gemini evaluation requires review: {error}"
        }


def check_requirement(requirement_id, requirement):
    """
    Retrieve documentation and evaluate a client requirement.
    """

    try:
        response = requests.post(
            API_URL,
            json={"query": requirement},
            timeout=30
        )

        response.raise_for_status()

        data = response.json()
        results = data.get("results", [])

        relevant_docs = []
        seen_sources = set()

        for result in results:
            content = result.get("content", "").strip()
            title = result.get("title", "")
            source = result.get("source", "")

            if not content or content.startswith("Link:"):
                continue

            if source in seen_sources:
                continue

            seen_sources.add(source)

            relevant_docs.append({
                "title": title,
                "content": content,
                "citation": source
            })

        # Ask Gemini to evaluate the retrieved evidence.
        evaluation = classify_requirement(
            requirement,
            relevant_docs
        )

        return {
            "requirement_id": requirement_id,
            "requirement": requirement,
            "relevant_documentation": relevant_docs,
            "source_citations": [
                doc["citation"] for doc in relevant_docs
            ],
            "support_status": evaluation["support_status"],
            "custom_development_may_be_required":
                evaluation["custom_development_may_be_required"],
            "additional_information_needed":
                evaluation["additional_information_needed"],
            "review_note": evaluation["review_note"]
        }

    except requests.RequestException as error:
        return {
            "requirement_id": requirement_id,
            "requirement": requirement,
            "relevant_documentation": [],
            "source_citations": [],
            "support_status": "UNKNOWN",
            "custom_development_may_be_required": "UNKNOWN",
            "additional_information_needed": True,
            "review_note": f"Knowledge Brain API error: {error}"
        }


if __name__ == "__main__":

    result = check_requirement(
        "REQ-001",
        "Businesses can claim imported listings and add more relevant information"
    )

    print("\nKNOWLEDGE CHECKER RESULT\n")
    print(json.dumps(result, indent=2, ensure_ascii=False))
