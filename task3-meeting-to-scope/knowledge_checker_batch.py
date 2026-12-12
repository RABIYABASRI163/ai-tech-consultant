
import json
from pathlib import Path

from knowledge_checker import check_requirement


BASE_DIR = Path(__file__).resolve().parent


def main():
    input_path = BASE_DIR / "all_extracted_requirements.json"

    data = json.loads(
        input_path.read_text(encoding="utf-8")
    )

    requirements = data["requirements"]
    results = []

    print(f"Checking {len(requirements)} requirements...\n")

    for index, item in enumerate(requirements, start=1):
        print(
            f"[{index}/{len(requirements)}] "
            f"{item['requirement_id']}"
        )

        result = check_requirement(
            item["requirement_id"],
            item["description"]
        )

        results.append(result)

        print(
            "Status:",
            result["support_status"],
            "| Documents:",
            len(result["relevant_documentation"])
        )

    output_path = BASE_DIR / "all_knowledge_results.json"

    output_path.write_text(
        json.dumps(results, indent=4, ensure_ascii=False),
        encoding="utf-8"
    )

    print("\n================================")
    print("KNOWLEDGE CHECKER BATCH COMPLETE")
    print("================================")
    print("Requirements checked:", len(results))
    print(
        "Documentation retrieved:",
        sum(bool(item["relevant_documentation"]) for item in results)
    )
    print("Saved to:", output_path)


if __name__ == "__main__":
    main()
