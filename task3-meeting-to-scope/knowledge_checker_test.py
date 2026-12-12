import json
from pathlib import Path
from jsonschema import validate

from knowledge_checker import check_requirement

result = check_requirement(
    "REQ-001",
    "Businesses can claim imported listings and add more relevant information"
)

schema_path = Path(__file__).parent / "schemas" / "knowledge_checker_schema.json"

with open(schema_path, "r", encoding="utf-8") as file:
    schema = json.load(file)

validate(instance=result, schema=schema)

print("\nKNOWLEDGE CHECKER AGENT TEST")
print("\nSchema validation: PASSED")
print(json.dumps(result, indent=2, ensure_ascii=False))