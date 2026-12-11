
import json
from pathlib import Path


def load_dataset(file_path):
    """Load evaluation prompts from a JSON file."""

    with open(file_path, "r", encoding="utf-8") as file:
        dataset = json.load(file)

    return dataset


def validate_dataset(dataset):
    """Validate the structure of the evaluation dataset."""

    required_fields = [
        "prompt_id",
        "category",
        "prompt",
        "responses",
        "reference_answer"
    ]

    seen_ids = set()

    for index, item in enumerate(dataset):

        for field in required_fields:
            if field not in item:
                raise ValueError(
                    f"Record {index} is missing field: {field}"
                )

        prompt_id = item["prompt_id"]

        if prompt_id in seen_ids:
            raise ValueError(
                f"Duplicate prompt ID: {prompt_id}"
            )

        seen_ids.add(prompt_id)

        if not isinstance(item["responses"], dict):
            raise ValueError(
                f"Invalid responses format in {prompt_id}"
            )

        for model in ["model_a", "model_b"]:
            if model not in item["responses"]:
                raise ValueError(
                    f"{model} response missing in {prompt_id}"
                )

            response = item["responses"][model]

            if not isinstance(response, str) or not response.strip():
                raise ValueError(
                    f"Invalid or empty response for {model} in {prompt_id}"
                )

    return True


def main():

    project_root = Path(__file__).resolve().parent.parent

    dataset_path = project_root / "data" / "prompts.json"

    dataset = load_dataset(dataset_path)

    validate_dataset(dataset)

    print("Dataset loaded successfully!")
    print(f"Total prompts: {len(dataset)}")

    print("\nAvailable evaluation prompts:")

    for item in dataset:
        print(
            f"{item['prompt_id']} | "
            f"{item['category']} | "
            f"{item['prompt']}"
        )


if __name__ == "__main__":
    main()
