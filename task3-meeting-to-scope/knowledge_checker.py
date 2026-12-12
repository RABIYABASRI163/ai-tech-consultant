
import json
import requests

API_URL = "http://127.0.0.1:8000/search"


def check_requirement(requirement_id, requirement):
    """
    Retrieve product documentation without making an LLM call.
    Classification remains conservative and requires human review.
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

        if relevant_docs:
            status = "NEEDS_REVIEW"
            note = (
                "Relevant documentation was retrieved. "
                "Automated semantic verification was not performed. "
                "A human reviewer must confirm whether the feature "
                "is supported."
            )
        else:
            status = "UNKNOWN"
            note = (
                "No relevant documentation was retrieved. "
                "Human review is required."
            )

        return {
            "requirement_id": requirement_id,
            "requirement": requirement,
            "relevant_documentation": relevant_docs,
            "source_citations": [
                doc["citation"] for doc in relevant_docs
            ],
            "support_status": status,
            "custom_development_may_be_required": "UNKNOWN",
            "additional_information_needed": True,
            "review_note": note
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
        "Businesses can claim imported listings and add more relevant information."
    )

    print(json.dumps(result, indent=2, ensure_ascii=False))
