
from requirement_checker import (
    load_requirements,
    validate_assessments,
    calculate_coverage
)


requirements = load_requirements("data/requirements.json")

prompt_id = "PROMPT_002"

# Simulated assessment of model_a's response.
assessments = [
    {
        "requirement_id": "REQ_002",
        "status": "not_met",
        "evidence": "The response uses two sentences instead of two bullet points."
    },
    {
        "requirement_id": "REQ_003",
        "status": "met",
        "evidence": "The response states that Python lists are ordered collections."
    },
    {
        "requirement_id": "REQ_004",
        "status": "met",
        "evidence": "The response states that Python lists are mutable."
    }
]

validated = validate_assessments(
    requirements,
    prompt_id,
    assessments
)

results = calculate_coverage(validated)

print("\nREQUIREMENT ASSESSMENT")
print("----------------------")

for item in validated:
    print(f"\nID: {item['requirement_id']}")
    print(f"Dimension: {item['dimension']}")
    print(f"Status: {item['status']}")
    print(f"Evidence: {item['evidence']}")

print("\nCOVERAGE SUMMARY")
print("----------------")
print(f"Total requirements: {results['total_requirements']}")
print(f"Met: {results['met']}")
print(f"Partially met: {results['partially_met']}")
print(f"Not met: {results['not_met']}")
print(f"Overall coverage: {results['coverage_percentage']}%")

print("\nDimension results:")

for dimension, data in results["dimension_results"].items():
    print(f"{dimension}: {data['coverage_percentage']}%")
