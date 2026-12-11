
import json

with open(
    "results/ai_evaluations_v5.json",
    "r",
    encoding="utf-8"
) as file:
    results = json.load(file)

for evaluation in results:

    print("\n" + "=" * 60)
    print(
        evaluation["prompt_id"],
        "-",
        evaluation["model_id"]
    )

    print("\nDIMENSION SCORES:")

    for dimension, result in evaluation["scores"].items():
        print(
            f"{dimension}: {result['score']}/5"
        )

    print("\nREQUIREMENT ASSESSMENTS:")

    for item in evaluation["requirement_assessments"]:
        print(
            f"{item['requirement_id']} | "
            f"{item['status']} | "
            f"{item['evidence']}"
        )

    coverage = evaluation["requirement_coverage"]

    print("\nCOVERAGE:")
    print(
        f"Overall: {coverage['coverage_percentage']}%"
    )

    for dimension, data in coverage["dimension_results"].items():
        print(
            f"{dimension}: "
            f"{data['coverage_percentage']}%"
        )
