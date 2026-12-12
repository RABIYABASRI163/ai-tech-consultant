import json
from knowledge_checker import check_requirement

result = check_requirement(
    "REQ-001",
    "Businesses can claim imported listings and add more relevant information"
)

print("\nKNOWLEDGE CHECKER AGENT TEST\n")
print(json.dumps(result, indent=2, ensure_ascii=False))