
import json


VALID_STATUSES = {"met", "partially_met", "not_met"}

VALID_DIMENSIONS = {
    "factual_accuracy",
    "instruction_following",
    "relevance",
    "completeness",
    "clarity"
}


def load_requirements(file_path):
    """Load and validate the requirement inventory."""

    with open(file_path, "r", encoding="utf-8") as file:
        data = json.load(file)

    if not isinstance(data, dict):
        raise ValueError("Requirements file must contain a JSON object.")

    prompts = data.get("prompts")

    if not isinstance(prompts, dict) or not prompts:
        raise ValueError("Requirements must contain a non-empty prompts object.")

    seen_ids = set()

    for prompt_id, requirements in prompts.items():
        if not isinstance(requirements, list) or not requirements:
            raise ValueError(
                f"Requirements for {prompt_id} must be a non-empty list."
            )

        for requirement in requirements:
            if not isinstance(requirement, dict):
                raise ValueError("Each requirement must be an object.")

            required_fields = {
                "requirement_id",
                "dimension",
                "type",
                "description"
            }

            if not required_fields.issubset(requirement):
                raise ValueError("A requirement is missing required fields.")

            requirement_id = requirement["requirement_id"]

            if not isinstance(requirement_id, str) or not requirement_id.strip():
                raise ValueError("Requirement ID must be a non-empty string.")

            if requirement_id in seen_ids:
                raise ValueError(f"Duplicate requirement ID: {requirement_id}")

            seen_ids.add(requirement_id)

            if requirement["dimension"] not in VALID_DIMENSIONS:
                raise ValueError(
                    f"Invalid dimension for {requirement_id}."
                )

            if not isinstance(requirement["description"], str) or not requirement["description"].strip():
                raise ValueError(
                    f"Description for {requirement_id} cannot be empty."
                )

    return data


def validate_assessments(requirements, prompt_id, assessments):
    """Validate Gemini's assessment of every expected requirement."""

    if not isinstance(assessments, list):
        raise ValueError("Assessments must be a list.")

    if prompt_id not in requirements["prompts"]:
        raise ValueError(f"Unknown prompt ID: {prompt_id}")

    expected = {
        requirement["requirement_id"]: requirement
        for requirement in requirements["prompts"][prompt_id]
    }

    received_ids = set()
    validated = []

    for assessment in assessments:
        if not isinstance(assessment, dict):
            raise ValueError("Each assessment must be an object.")

        requirement_id = assessment.get("requirement_id")

        if requirement_id not in expected:
            raise ValueError(
                f"Unexpected requirement ID: {requirement_id}"
            )

        if requirement_id in received_ids:
            raise ValueError(
                f"Duplicate assessment: {requirement_id}"
            )

        status = assessment.get("status")

        if status not in VALID_STATUSES:
            raise ValueError(
                f"Invalid status for {requirement_id}: {status}"
            )

        evidence = assessment.get("evidence")

        if not isinstance(evidence, str) or not evidence.strip():
            raise ValueError(
                f"Missing evidence for {requirement_id}."
            )

        requirement = expected[requirement_id]

        validated.append({
            "requirement_id": requirement_id,
            "dimension": requirement["dimension"],
            "type": requirement["type"],
            "description": requirement["description"],
            "status": status,
            "evidence": evidence.strip()
        })

        received_ids.add(requirement_id)

    missing_ids = set(expected.keys()) - received_ids

    if missing_ids:
        raise ValueError(
            f"Missing assessments for: {sorted(missing_ids)}"
        )

    return validated


def calculate_coverage(validated_assessments):
    """Calculate overall and dimension-level requirement coverage."""

    weights = {
        "met": 1.0,
        "partially_met": 0.5,
        "not_met": 0.0
    }

    total = len(validated_assessments)

    if total == 0:
        raise ValueError("Cannot calculate coverage without assessments.")

    weighted_total = sum(
        weights[item["status"]]
        for item in validated_assessments
    )

    dimension_results = {}

    for dimension in VALID_DIMENSIONS:
        items = [
            item for item in validated_assessments
            if item["dimension"] == dimension
        ]

        if not items:
            continue

        dimension_weight = sum(
            weights[item["status"]]
            for item in items
        )

        dimension_results[dimension] = {
            "total_requirements": len(items),
            "coverage_percentage": round(
                dimension_weight / len(items) * 100, 2
            )
        }

    return {
        "total_requirements": total,
        "met": sum(
            item["status"] == "met"
            for item in validated_assessments
        ),
        "partially_met": sum(
            item["status"] == "partially_met"
            for item in validated_assessments
        ),
        "not_met": sum(
            item["status"] == "not_met"
            for item in validated_assessments
        ),
        "coverage_percentage": round(
            weighted_total / total * 100, 2
        ),
        "dimension_results": dimension_results
    }
