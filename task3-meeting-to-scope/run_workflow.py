
import json
from pathlib import Path

from estimator import estimate_requirements
from diff_agent import compare_requirements
from writer_agent import generate_proposal


BASE_DIR = Path(__file__).resolve().parent


def load_json(filename):
    path = BASE_DIR / filename
    return json.loads(path.read_text(encoding="utf-8"))


def save_json(filename, data):
    path = BASE_DIR / filename
    path.write_text(
        json.dumps(data, indent=4, ensure_ascii=False),
        encoding="utf-8"
    )


def run_workflow():

    print("\n======================================")
    print(" TASK 3 - MEETING TO SCOPE WORKFLOW")
    print("======================================\n")

    # STEP 1: Load previously extracted requirements
    print("[1/6] Loading saved requirements...")

    requirements_data = load_json(
        "all_extracted_requirements.json"
    )
    all_requirements = requirements_data["requirements"]

    print("Requirements loaded:", len(all_requirements))

    # STEP 2: Load clarification questions
    print("\n[2/6] Loading clarification questions...")

    question_result = load_json(
        "all_clarification_questions.json"
    )
    questions = question_result["clarification_questions"]

    print("Clarification questions loaded:", len(questions))

    # STEP 3: Load Knowledge Checker results
    print("\n[3/6] Loading Knowledge Checker results...")

    knowledge_results = load_json(
        "all_knowledge_results.json"
    )

    print("Knowledge results loaded:", len(knowledge_results))

    # STEP 4: Estimate development effort
    print("\n[4/6] Estimating development effort...")

    estimate_result = estimate_requirements(
        extracted_requirements=all_requirements,
        clarification_questions=questions,
        knowledge_results=knowledge_results
    )

    save_json("all_estimates.json", estimate_result)

    estimate_values = [
        item["total_estimated_hours"]
        for item in estimate_result["estimates"]
    ]

    if any(value is None for value in estimate_values):
        total_hours = None
    else:
        total_hours = sum(estimate_values)

    estimates_for_writer = {
        "estimates": estimate_result["estimates"],
        "total_estimated_hours": total_hours
    }

    # STEP 5: Compare original and updated scope
    print("\n[5/6] Comparing scope changes...")

    original_requirements = [
        {
            "requirement_id": item["requirement_id"],
            "description": item["description"]
        }
        for item in all_requirements
        if item["meeting_number"] in [1, 2]
    ]

    # Business-name search was explicitly removed in Meeting 2.
    # Exclude the original requirement from the current scope.
    updated_requirements = [
        {
            "requirement_id": item["requirement_id"],
            "description": item["description"]
        }
        for item in all_requirements
        if item["requirement_id"] != "REQ-M1-004"
    ]

    diff_result = compare_requirements(
        original_requirements,
        updated_requirements
    )

    save_json("all_scope_changes.json", diff_result)

    # STEP 6: Generate proposal
    print("\n[6/6] Generating project proposal...")

    proposal = generate_proposal(
        requirements=[
            item["description"]
            for item in all_requirements
        ],
        estimates=estimates_for_writer,
        diff_results=diff_result
    )

    save_json("final_proposal.json", proposal)

    print("\n======================================")
    print(" WORKFLOW COMPLETED")
    print("======================================")
    print("Requirements:", len(all_requirements))
    print("Clarification questions:", len(questions))
    print("Knowledge checks:", len(knowledge_results))
    print("Scope changes:", len(diff_result["changes"]))
    print("Approval status:", proposal["approval_status"])
    print("Proposal saved to final_proposal.json")


if __name__ == "__main__":
    run_workflow()
