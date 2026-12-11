
def validate_score(score):
    """Validate an evaluation score."""

    if not isinstance(score, int) or isinstance(score, bool):
        raise ValueError("Score must be an integer.")

    if score < 1 or score > 5:
        raise ValueError("Score must be between 1 and 5.")

    return True


def calculate_average(scores):
    """Calculate the average evaluation score."""

    if not scores:
        raise ValueError("Cannot calculate average of empty scores.")

    for score in scores:
        validate_score(score)

    return round(sum(scores) / len(scores), 2)


def compare_evaluators(human_score, ai_score):
    """Compare human and AI evaluation scores."""

    validate_score(human_score)
    validate_score(ai_score)

    difference = abs(human_score - ai_score)

    return {
        "human_score": human_score,
        "ai_score": ai_score,
        "score_difference": difference,
        "agreement": difference == 0
    }


if __name__ == "__main__":

    human_scores = [1, 5, 4, 3, 5]

    ai_scores = [1, 4, 4, 3, 5]

    print("Human average:", calculate_average(human_scores))

    print("AI average:", calculate_average(ai_scores))

    comparison = compare_evaluators(1, 1)

    print("\nEvaluator comparison:")
    print(comparison)
