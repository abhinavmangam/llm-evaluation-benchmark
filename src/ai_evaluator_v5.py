import time
import json
import os
from pathlib import Path
from google.genai.errors import ServerError
from dotenv import load_dotenv
from google import genai
from requirement_checker import (
    load_requirements,
    validate_assessments,
    calculate_coverage
)


# --------------------------------------------------
# 1. Project configuration
# --------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parent.parent

DATA_PATH = PROJECT_ROOT / "data" / "prompts.json"
RUBRIC_PATH = (
    PROJECT_ROOT / "evaluation_rubrics" / "scoring_rubric_v3.json"
)

RESULTS_PATH = PROJECT_ROOT / "results" / "ai_evaluations_v5.json"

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


def build_evaluation_prompt(prompt_data, model_id, rubric, requirements):

    candidate_response = prompt_data["responses"][model_id]

    evaluation_input = {
        "prompt_id": prompt_data["prompt_id"],
        "category": prompt_data["category"],
        "original_prompt": prompt_data["prompt"],
        "candidate_response": candidate_response,
        "reference_answer": prompt_data["reference_answer"],
        "scoring_rubric": rubric,
        "requirements": requirements["prompts"][prompt_data["prompt_id"]]
    }

    return f"""
You are an independent and consistent LLM evaluation judge.

Evaluate the candidate response using the original prompt,
reference answer, and supplied scoring rubric.

EVALUATION INPUT:
{json.dumps(evaluation_input, indent=2)}

SCORING REQUIREMENTS:

Score each of these five dimensions independently from 1 to 5:

1. factual_accuracy
2. instruction_following
3. relevance
4. completeness
5. clarity

Use the supplied rubric and its scoring guidelines.

DIMENSION ISOLATION RULES:

1. Factual accuracy:
Evaluate whether the factual claims are correct.
Do not penalize formatting or missing information here.

2. Instruction following:
Evaluate compliance with explicit instructions, including
requested format, structure, quantity, and constraints.

3. Relevance:
Evaluate whether the response addresses the topic and intent.
A factually incorrect response can still be relevant.

4. Completeness:
Evaluate whether all requested information and concepts
are covered.
Do not penalize missing formatting or presentation requirements
under completeness when the requested information is present.
Evaluate missing content under completeness.

5. Clarity:
Evaluate whether the response is understandable and coherent.
Do not penalize formatting failures unless they genuinely
make the response difficult to understand.

SCORING CONSISTENCY RULES:

- Evaluate each dimension independently.
- Do not automatically apply the same penalty to multiple
  dimensions for one issue.
- Apply a penalty to multiple dimensions only when the issue
  genuinely affects each dimension.
- Do not assume that a formatting failure means the response
  is factually incorrect, irrelevant, incomplete, or unclear.
- Do not assume that a factually incorrect answer is irrelevant.
- Use the original prompt as the primary source of requirements.
- Use the reference answer as supporting evidence, not as
  a requirement to reproduce exact wording.
- Apply the supplied 1-5 scoring descriptions consistently.
- A score of 1 means the dimension is very poor.
- A score of 3 means acceptable performance, including
  partial compliance where appropriate.
- A score of 5 means excellent performance for that dimension.
- Do not inflate or reduce scores merely to agree with
  another evaluator.
- Provide a separate, evidence-based justification for every score.


REQUIREMENT-LEVEL ASSESSMENT:
The example JSON structure is illustrative only.
Return one assessment for every requirement ID supplied
in the evaluation input, not just REQ_001.

Assess every requirement provided in the requirements inventory.

For each requirement:

1. Use its exact requirement_id.
2. Determine whether it is met, partially_met, or not_met.
3. Provide specific evidence from the candidate response.
4. Do not invent additional requirements.
5. Do not omit any supplied requirement.
6. Do not use formatting failures to penalize content requirements.
7. Do not use missing content to penalize unrelated formatting requirements.
8. Assess each requirement independently.

STATUS DEFINITIONS:

- met: The candidate response satisfies the requirement.
- partially_met: The candidate response satisfies only part of the requirement.
- not_met: The candidate response does not satisfy the requirement.

Evidence must explain what the candidate response actually contains or fails to contain.
Do not invent quotations or claim that information is present when it is absent.

Return only valid JSON.
Do not use Markdown code fences or additional commentary.

REQUIRED JSON STRUCTURE:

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
    }},
        "requirement_assessments": [
        {{
            "requirement_id": "REQ_001",
            "status": "met",
            "evidence": "Evidence from the candidate response."
        }}
    ]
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


def evaluate_response(prompt_data, model_id, rubric, requirements):

    evaluation_prompt = build_evaluation_prompt(
        prompt_data,
        model_id,
        rubric,
        requirements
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

    validated_assessments = validate_assessments(
        requirements,
        prompt_data["prompt_id"],
        evaluation.get("requirement_assessments")
    )

    coverage = calculate_coverage(validated_assessments)

    evaluation["requirement_assessments"] = validated_assessments
    evaluation["requirement_coverage"] = coverage

    return evaluation



# --------------------------------------------------
# 7. Main execution
# --------------------------------------------------



def main():

    prompts = load_json_file(DATA_PATH)
    rubric = load_json_file(RUBRIC_PATH)
    requirements = load_requirements("data/requirements.json")

    # Load previous results if the file already exists.
    RESULTS_PATH.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    if RESULTS_PATH.exists() and RESULTS_PATH.stat().st_size > 0:
        results = load_json_file(RESULTS_PATH)
        print(f"Resuming from {len(results)} saved evaluations.")
    else:
        results = []

    # Identify evaluations that have already completed.
    completed = {
        (item["prompt_id"], item["model_id"])
        for item in results
    }

    for prompt_data in prompts:

        for model_id in ["model_a", "model_b"]:

            evaluation_key = (
                prompt_data["prompt_id"],
                model_id
            )

            # Skip evaluations that are already saved.
            if evaluation_key in completed:
                print(
                    f"Skipping {prompt_data['prompt_id']} "
                    f"- {model_id}: already completed."
                )
                continue

            print(
                f"Evaluating {prompt_data['prompt_id']} - {model_id}"
            )

            # Retry temporary server and evaluation errors.
            max_attempts = 3

            for attempt in range(1, max_attempts + 1):

                try:
                    evaluation = evaluate_response(
                        prompt_data,
                        model_id,
                        rubric,
                        requirements
                    )

                    break

                except (ServerError, ValueError) as error:

                    if attempt == max_attempts:
                        print(
                            f"Evaluation failed after {max_attempts} attempts."
                        )
                        print(f"Last error: {error}")
                        raise

                    delay = 2 ** attempt

                    print(f"Evaluation error: {error}")
                    print(
                        f"Attempt {attempt}/{max_attempts} failed."
                    )
                    print(f"Retrying in {delay} seconds...")

                    time.sleep(delay)

            # Save each successful evaluation immediately.
            results.append(evaluation)

            with open(RESULTS_PATH, "w", encoding="utf-8") as file:
                json.dump(results, file, indent=4)

            completed.add(evaluation_key)

            print("Evaluation completed and saved.\n")

    print("AI evaluations saved successfully!")
    print(f"Total evaluations: {len(results)}")
    print(f"Saved to: {RESULTS_PATH}")


if __name__ == "__main__":
    main()
