import requests

API_URL = "http://127.0.0.1:8000/search"


def check_requirement(requirement_id, requirement):
    """
    Check whether a project requirement is supported
    by Brilliant Directories documentation.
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

        for result in results:
            content = result.get("content", "").strip()
            title = result.get("title", "")
            source = result.get("source", "")

            if not content or content.startswith("Link:"):
                continue

            relevant_docs.append({
                "title": title,
                "content": content,
                "citation": source
            })

        # Do not claim support without clear evidence.
        status = "NEEDS_REVIEW"
        custom_development = "UNKNOWN"

        if relevant_docs:
            status = "NEEDS_REVIEW"

        return {
            "requirement_id": requirement_id,
            "requirement": requirement,
            "relevant_documentation": relevant_docs,
            "source_citations": [
                doc["citation"] for doc in relevant_docs
            ],
            "support_status": status,
            "custom_development_may_be_required": custom_development,
            "additional_information_needed": True,
            "review_note": (
                "Retrieved documentation must be checked by an AI "
                "reasoning step or human reviewer before confirming "
                "that the requirement is supported."
            )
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

    test_requirement = {
        "requirement_id": "REQ-001",
        "requirement": (
            "Businesses can claim imported listings "
            "and add more relevant information"
        )
    }

    result = check_requirement(
        test_requirement["requirement_id"],
        test_requirement["requirement"]
    )

    print("\nKNOWLEDGE CHECKER RESULT\n")
    print(result)