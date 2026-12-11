# Part A: Import necessary libraries
import json
from pathlib import Path


# Project configuration
PROJECT_ROOT = Path(__file__).resolve().parent.parent

HUMAN_RESULTS_PATH = (
    PROJECT_ROOT / "results" / "human_evaluations_v2.json"
)

AI_RESULTS_PATH = (
    PROJECT_ROOT / "results" / "ai_evaluations_v2.json"
)

COMPARISON_RESULTS_PATH = (
    PROJECT_ROOT / "results" / "comparison_results_v2.json"
)

DIMENSIONS = [
    "factual_accuracy",
    "instruction_following",
    "relevance",
    "completeness",
    "clarity"
]

# Part B: Load evaluation results
def load_json_file(file_path):
    """Load JSON data from a file."""

    with open(file_path, "r", encoding="utf-8") as file:
        return json.load(file)

# Part C: Compare one human evaluation with one AI evaluation

def compare_single_evaluation(human, ai):
    """Compare the scores from one human and one AI evaluation."""

    dimension_results = {}

    differences = []
    exact_matches = 0

    for dimension in DIMENSIONS:

        human_score = human["scores"][dimension]
        ai_score = ai["scores"][dimension]["score"]

        difference = abs(human_score - ai_score)

        if difference == 0:
            exact_matches += 1

        differences.append(difference)

        dimension_results[dimension] = {
            "human_score": human_score,
            "ai_score": ai_score,
            "absolute_difference": difference,
            "exact_agreement": difference == 0,
            "human_justification": human.get(
                "justifications", {}
            ).get(dimension, ""),
            "ai_justification": ai["scores"][dimension].get(
                "justification", ""
            )
        }

    human_average = round(
        sum(human["scores"].values()) / len(DIMENSIONS), 2
    )

    ai_average = round(
        sum(ai["scores"][dimension]["score"] for dimension in DIMENSIONS)
        / len(DIMENSIONS),
        2
    )

    return {
        "evaluation_id": human["evaluation_id"],
        "prompt_id": human["prompt_id"],
        "model_id": human["model_id"],
        "human_overall_score": human_average,
        "ai_overall_score": ai_average,
        "overall_score_difference": round(
            abs(human_average - ai_average), 2
        ),
        "exact_dimension_matches": exact_matches,
        "dimension_count": len(DIMENSIONS),
        "dimension_agreement_percentage": round(
            (exact_matches / len(DIMENSIONS)) * 100, 2
        ),
        "mean_absolute_error": round(
            sum(differences) / len(differences), 2
        ),
        "dimensions": dimension_results
    }


# Part D: Match all six evaluations

def compare_all_evaluations(human_evaluations, ai_evaluations):
    """Match human and AI records and compare their scores."""

    ai_lookup = {
        (item["prompt_id"], item["model_id"]): item
        for item in ai_evaluations
    }

    comparisons = []

    for human in human_evaluations:

        key = (human["prompt_id"], human["model_id"])

        if key not in ai_lookup:
            raise ValueError(
                f"No matching AI evaluation found for {key}"
            )

        ai = ai_lookup[key]

        comparisons.append(
            compare_single_evaluation(human, ai)
        )

    if len(ai_lookup) != len(comparisons):
        raise ValueError(
            "Human and AI evaluation counts do not match."
        )

    return comparisons

# Creating the disagreement report function


def build_disagreement_report(comparisons):
    """Identify every dimension where human and AI scores differ."""

    disagreements = []

    for comparison in comparisons:

        for dimension, result in comparison["dimensions"].items():

            if not result["exact_agreement"]:

                disagreements.append({
                    "prompt_id": comparison["prompt_id"],
                    "model_id": comparison["model_id"],
                    "dimension": dimension,
                    "human_score": result["human_score"],
                    "ai_score": result["ai_score"],
                    "absolute_difference": result["absolute_difference"],
                    "human_justification": result["human_justification"],
                    "ai_justification": result["ai_justification"]
                })

    return {
        "total_disagreements": len(disagreements),
        "disagreements": disagreements
    }



# Part E: Calculate overall benchmark statistics


def calculate_benchmark_statistics(comparisons):
    """Calculate overall and dimension-level agreement."""

    total_matches = sum(
        item["exact_dimension_matches"]
        for item in comparisons
    )

    total_dimensions = sum(
        item["dimension_count"]
        for item in comparisons
    )

    total_absolute_difference = sum(
        item["mean_absolute_error"] * item["dimension_count"]
        for item in comparisons
    )

    dimension_statistics = {}

    for dimension in DIMENSIONS:

        matches = sum(
            1
            for item in comparisons
            if item["dimensions"][dimension]["exact_agreement"]
        )

        errors = [
            item["dimensions"][dimension]["absolute_difference"]
            for item in comparisons
        ]

        dimension_statistics[dimension] = {
            "exact_matches": matches,
            "total_comparisons": len(comparisons),
            "agreement_percentage": round(
                (matches / len(comparisons)) * 100, 2
            ),
            "mean_absolute_error": round(
                sum(errors) / len(errors), 2
            )
        }

    return {
        "total_evaluation_pairs": len(comparisons),
        "total_dimension_comparisons": total_dimensions,
        "exact_dimension_matches": total_matches,
        "overall_exact_agreement_percentage": round(
            (total_matches / total_dimensions) * 100, 2
        ),
        "overall_mean_absolute_error": round(
            total_absolute_difference / total_dimensions, 2
        ),
        "dimension_statistics": dimension_statistics
    }

# Part F: Main execution


def main():

    print("Loading human evaluations...")
    human_evaluations = load_json_file(HUMAN_RESULTS_PATH)

    print("Loading AI evaluations...")
    ai_evaluations = load_json_file(AI_RESULTS_PATH)

    print("Comparing evaluations...")

    comparisons = compare_all_evaluations(
        human_evaluations,
        ai_evaluations
    )

    statistics = calculate_benchmark_statistics(comparisons)
    disagreement_report = build_disagreement_report(comparisons)

    output = {
        "project": "LLM Evaluation Benchmark",
        "comparison_method": "Human vs AI",
        "comparisons": comparisons,
        "benchmark_statistics": statistics,
        "disagreement_report": disagreement_report
    }

    with open(
        COMPARISON_RESULTS_PATH,
        "w",
        encoding="utf-8"
    ) as file:
        json.dump(output, file, indent=4)

    print("\nComparison completed successfully!")
    print("Evaluation pairs:", len(comparisons))
    print(
        "Exact agreement:",
        statistics["overall_exact_agreement_percentage"],
        "%"
    )
    print(
        "Mean absolute error:",
        statistics["overall_mean_absolute_error"]
    )
    print("Saved to:", COMPARISON_RESULTS_PATH)
    print(
        "Total disagreements:",
        disagreement_report["total_disagreements"]
    )


if __name__ == "__main__":
    main()
