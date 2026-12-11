
import json
from pathlib import Path
from datetime import datetime, timezone

from scoring_engine import validate_score, calculate_average



def validate_evaluation(evaluation):
    """Validate the structure and scores of a human evaluation."""

    required_fields = [
        "evaluation_id",
        "prompt_id",
        "model_id",
        "evaluator_type",
        "scores",
        "justifications"
    ]

    for field in required_fields:
        if field not in evaluation:
            raise ValueError(f"Missing required field: {field}")

    dimensions = [
        "factual_accuracy",
        "instruction_following",
        "relevance",
        "completeness",
        "clarity"
    ]

    scores = evaluation["scores"]

    if not isinstance(scores, dict):
        raise ValueError("Scores must be stored as a dictionary.")

    if set(scores.keys()) != set(dimensions):
        raise ValueError("All five evaluation dimensions are required.")

    for dimension in dimensions:
        validate_score(scores[dimension])

    justifications = evaluation["justifications"]

    if not isinstance(justifications, dict):
        raise ValueError("Justifications must be stored as a dictionary.")

    if set(justifications.keys()) != set(dimensions):
        raise ValueError("A justification is required for all five dimensions.")

    for dimension in dimensions:
        if not isinstance(justifications[dimension], str):
            raise ValueError(
                f"Justification for {dimension} must be text."
            )

        if not justifications[dimension].strip():
            raise ValueError(
                f"Justification for {dimension} cannot be empty."
            )

    return True



def save_evaluation(evaluation, output_path):
    """Validate and save a human evaluation to JSON."""

    validate_evaluation(evaluation)

    output_path.parent.mkdir(parents=True, exist_ok=True)


    if output_path.exists() and output_path.stat().st_size > 0:

        try:
            with open(output_path, "r", encoding="utf-8") as file:
                evaluations = json.load(file)
        except json.JSONDecodeError as error:
            raise ValueError(
                f"Evaluation file contains invalid JSON: {output_path}"
                ) from error
    else:
        evaluations = []


    if not isinstance(evaluations, list):
        raise ValueError("Existing evaluation file must contain a JSON list.")

    evaluation_id = evaluation["evaluation_id"]

    for existing in evaluations:
        if existing.get("evaluation_id") == evaluation_id:
            print("This evaluation has already been saved.")
            return False

    evaluation["overall_score"] = calculate_average(
        list(evaluation["scores"].values())
    )

    evaluation["evaluated_at"] = datetime.now(
        timezone.utc
    ).isoformat()

    evaluations.append(evaluation)

    with open(output_path, "w", encoding="utf-8") as file:
        json.dump(evaluations, file, indent=4)

    print("Human evaluation saved successfully!")
    print(f"Evaluation ID: {evaluation_id}")
    print(f"Overall score: {evaluation['overall_score']}/5")

    return True


def main():

    project_root = Path(__file__).resolve().parent.parent

    output_path = project_root / "results" / "human_evaluations_v2.json"







    evaluation = {
    "evaluation_id": "HUMAN_V2_PROMPT_003_MODEL_B",
    "prompt_id": "PROMPT_003",
    "model_id": "model_b",
    "evaluator_type": "human",

    "scores": {
        "factual_accuracy": 5,
        "instruction_following": 5,
        "relevance": 5,
        "completeness": 5,
        "clarity": 5
    },

    "justifications": {
        "factual_accuracy": (
            "The response correctly explains that lists are mutable "
            "and tuples are immutable, and describes their usual syntax."
        ),
        "instruction_following": (
            "It provides two differences as requested."
        ),
        "relevance": (
            "Both statements directly address differences between "
            "Python lists and tuples."
        ),
        "completeness": (
            "It covers both requested differences: mutability "
            "and usual syntax."
        ),
        "clarity": (
            "The explanation is concise, understandable, and clearly "
            "communicates both differences."
        )
    }
}



    save_evaluation(evaluation, output_path)


if __name__ == "__main__":
    main()
