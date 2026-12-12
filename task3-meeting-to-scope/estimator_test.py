
import json
from pathlib import Path
from jsonschema import validate

from estimator import estimate_requirements


requirements = [
    {
        "requirement_id": "REQ-001",
        "description": (
            "Businesses can claim imported listings "
            "and add more relevant information."
        ),
        "confidence": "HIGH",
        "clarification_required": False
    }
]

knowledge_results = [
    {
        "requirement_id": "REQ-001",
        "support_status": "SUPPORTED",
        "custom_development_may_be_required": "UNKNOWN"
    }
]

result = estimate_requirements(
    extracted_requirements=requirements,
    knowledge_results=knowledge_results
)

schema_path = (
    Path(__file__).parent
    / "schemas"
    / "estimator_schema.json"
)

with open(schema_path, "r", encoding="utf-8") as file:
    schema = json.load(file)

validate(instance=result, schema=schema)

print("\nESTIMATOR AGENT TEST")
print("\nSchema validation: PASSED")
print("\nEstimated development hours:")

for estimate in result["estimates"]:
    print(
        estimate["requirement_id"],
        "Total:",
        estimate["total_estimated_hours"],
        "hours"
    )

print("\nComplete result:")
print(json.dumps(result, indent=2, ensure_ascii=False))
