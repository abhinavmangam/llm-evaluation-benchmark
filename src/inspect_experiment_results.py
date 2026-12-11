
import json
from pathlib import Path

results_folder = Path("results")

experiment_files = {
    1: "comparison_results.json",
    2: "comparison_results_v2.json",
    3: "comparison_results_v3.json",
    4: "comparison_results_v4.json",
    5: "comparison_results_v5.json",
    6: "comparison_results_v6.json"
}

for run_number, filename in experiment_files.items():

    file_path = results_folder / filename

    print("\n" + "=" * 60)
    print(f"RUN {run_number}")
    print("=" * 60)

    with open(file_path, "r", encoding="utf-8") as file:
        data = json.load(file)

    statistics = data["benchmark_statistics"]
    disagreement_report = data["disagreement_report"]

    print("Evaluation pairs:",
          statistics["total_evaluation_pairs"])

    print("Dimension comparisons:",
          statistics["total_dimension_comparisons"])

    print("Exact matches:",
          statistics["exact_dimension_matches"])

    print("Agreement:",
          statistics["overall_exact_agreement_percentage"], "%")

    print("MAE:",
          statistics["overall_mean_absolute_error"])

    print("Disagreements:",
          disagreement_report["total_disagreements"])
