
import json
import os
from pathlib import Path

from dotenv import load_dotenv
from google import genai


# --------------------------------------------------
# 1. Project configuration
# --------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parent.parent

DATA_PATH = PROJECT_ROOT / "data" / "prompts.json"
RUBRIC_PATH = (
    PROJECT_ROOT / "evaluation_rubrics" / "scoring_rubric_v2.json"
)

RESULTS_PATH = PROJECT_ROOT / "results" / "ai_evaluations_v2.json"

MODEL_NAME = "gemini-3.5-flash-lite"


# --------------------------------------------------
# 2. Initialize Gemini
# --------------------------------------------------

load_dotenv(PROJECT_ROOT / ".env")

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError("Gemini API key not found.")

client = genai.Client(api_key=api_key)


# --------------------------------------------------
# 3. Load project data
# --------------------------------------------------

def load_json_file(file_path):
    """Load and return JSON data from a file."""

    with open(file_path, "r", encoding="utf-8") as file:
        return json.load(file)


# --------------------------------------------------
# 4. Build evaluator prompt
# --------------------------------------------------

def build_evaluation_prompt(prompt_data, model_id, rubric):

    candidate_response = prompt_data["responses"][model_id]

    evaluation_input = {
        "prompt_id": prompt_data["prompt_id"],
        "category": prompt_data["category"],
        "original_prompt": prompt_data["prompt"],
        "candidate_response": candidate_response,
        "reference_answer": prompt_data["reference_answer"],
        "scoring_rubric": rubric
    }

    return f"""
You are an independent LLM evaluation judge.

Evaluate the candidate response using the supplied information.

EVALUATION INPUT:
{json.dumps(evaluation_input, indent=2)}

SCORING REQUIREMENTS:

Score each of these five dimensions from 1 to 5:
1. factual_accuracy
2. instruction_following
3. relevance
4. completeness
5. clarity

Use the supplied scoring rubric for each dimension.

Important rules:
- Evaluate the candidate response, not the reference answer.
- Use the reference answer as supporting evidence where relevant.
- Do not automatically give a high score just because the response sounds confident.
- Follow the original prompt's requirements.
- Give a short, evidence-based justification for each score.
- If a dimension cannot be fully assessed, explain why.
- Return only valid JSON. Do not use Markdown code fences.

Required JSON structure:

{{
    "prompt_id": "{prompt_data['prompt_id']}",
    "model_id": "{model_id}",
    "evaluator_type": "ai",
    "scores": {{
        "factual_accuracy": {{
            "score": 1,
            "justification": "Explanation"
        }},
        "instruction_following": {{
            "score": 1,
            "justification": "Explanation"
        }},
        "relevance": {{
            "score": 1,
            "justification": "Explanation"
        }},
        "completeness": {{
            "score": 1,
            "justification": "Explanation"
        }},
        "clarity": {{
            "score": 1,
            "justification": "Explanation"
        }}
    }}
}}
"""


# --------------------------------------------------
# 5. Validate AI evaluation
# --------------------------------------------------

REQUIRED_DIMENSIONS = {
    "factual_accuracy",
    "instruction_following",
    "relevance",
    "completeness",
    "clarity"
}


def validate_ai_evaluation(evaluation, prompt_id, model_id):
    """Validate the structure and scores returned by Gemini."""

    if not isinstance(evaluation, dict):
        raise ValueError("Evaluation must be a JSON object.")

    if evaluation.get("prompt_id") != prompt_id:
        raise ValueError("Incorrect prompt ID in AI evaluation.")

    if evaluation.get("model_id") != model_id:
        raise ValueError("Incorrect model ID in AI evaluation.")

    if evaluation.get("evaluator_type") != "ai":
        raise ValueError("Evaluator type must be 'ai'.")

    scores = evaluation.get("scores")

    if not isinstance(scores, dict):
        raise ValueError("Scores must be a dictionary.")

    if set(scores.keys()) != REQUIRED_DIMENSIONS:
        raise ValueError("Missing or unexpected scoring dimensions.")

    for dimension, result in scores.items():

        if not isinstance(result, dict):
            raise ValueError(
                f"{dimension} must contain a score and justification."
            )

        score = result.get("score")

        if isinstance(score, bool) or not isinstance(score, int):
            raise ValueError(f"{dimension} score must be an integer.")

        if not 1 <= score <= 5:
            raise ValueError(f"{dimension} score must be between 1 and 5.")

        justification = result.get("justification")

        if not isinstance(justification, str) or not justification.strip():
            raise ValueError(f"{dimension} needs a justification.")

    return True

# --------------------------------------------------
# 6. Evaluate one candidate response
# --------------------------------------------------

def evaluate_response(prompt_data, model_id, rubric):

    evaluation_prompt = build_evaluation_prompt(
        prompt_data,
        model_id,
        rubric
    )

    response = client.models.generate_content(
        model=MODEL_NAME,
        contents=evaluation_prompt
    )

    if not response.text:
        raise ValueError("Gemini returned an empty response.")

    try:
        evaluation = json.loads(response.text)
    except json.JSONDecodeError as error:
        raise ValueError(
            "Gemini returned invalid JSON."
        ) from error

    validate_ai_evaluation(
    evaluation,
    prompt_data["prompt_id"],
    model_id
)
    return evaluation


# --------------------------------------------------
# 7. Main execution
# --------------------------------------------------

def main():

    prompts = load_json_file(DATA_PATH)
    rubric = load_json_file(RUBRIC_PATH)

    results = []

    for prompt_data in prompts:

        for model_id in ["model_a", "model_b"]:

            print(
                f"Evaluating {prompt_data['prompt_id']} - {model_id}"
            )

            evaluation = evaluate_response(
                prompt_data,
                model_id,
                rubric
            )

            results.append(evaluation)

            print("Evaluation completed.\n")

    RESULTS_PATH.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    with open(RESULTS_PATH, "w", encoding="utf-8") as file:
        json.dump(results, file, indent=4)

    print("AI evaluations saved successfully!")
    print(f"Total evaluations: {len(results)}")
    print(f"Saved to: {RESULTS_PATH}")


if __name__ == "__main__":
    main()
