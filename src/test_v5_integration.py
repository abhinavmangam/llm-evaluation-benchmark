
from ai_evaluator_v5 import (
    load_json_file,
    build_evaluation_prompt,
    validate_ai_evaluation
)

from requirement_checker import (
    load_requirements,
    validate_assessments,
    calculate_coverage
)


# Load project data
prompts = load_json_file("data/prompts.json")
rubric = load_json_file(
    "evaluation_rubrics/scoring_rubric_v3.json"
)
requirements = load_requirements("data/requirements.json")

# Select one candidate response
prompt_data = prompts[1]
model_id = "model_a"

# Test prompt construction
evaluation_prompt = build_evaluation_prompt(
    prompt_data,
    model_id,
    rubric,
    requirements
)

assert "requirement_assessments" in evaluation_prompt
assert "REQ_002" in evaluation_prompt
assert "REQ_003" in evaluation_prompt
assert "REQ_004" in evaluation_prompt

# Simulate a valid Gemini response
sample_evaluation = {
    "prompt_id": "PROMPT_002",
    "model_id": "model_a",
    "evaluator_type": "ai",
    "scores": {
        "factual_accuracy": {
            "score": 5,
            "justification": "The information is accurate."
        },
        "instruction_following": {
            "score": 3,
            "justification": "The response does not use bullet points."
        },
        "relevance": {
            "score": 5,
            "justification": "The response addresses the topic."
        },
        "completeness": {
            "score": 5,
            "justification": "Both requested concepts are present."
        },
        "clarity": {
            "score": 5,
            "justification": "The response is understandable."
        }
    }
}

# Validate the five-dimensional scores
assert validate_ai_evaluation(
    sample_evaluation,
    "PROMPT_002",
    "model_a"
)

# Simulate requirement-level assessments
sample_assessments = [
    {
        "requirement_id": "REQ_002",
        "status": "not_met",
        "evidence": "The response uses sentences instead of two bullet points."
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
    "PROMPT_002",
    sample_assessments
)

coverage = calculate_coverage(validated)

print("V5 LOCAL INTEGRATION CHECK PASSED")
print("Prompt construction: OK")
print("Score validation: OK")
print("Requirement validation: OK")
print("Coverage calculation: OK")
print("Coverage:", coverage["coverage_percentage"], "%")
