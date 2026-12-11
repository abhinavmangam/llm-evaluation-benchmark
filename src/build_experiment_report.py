
import json
import csv
from pathlib import Path


RESULTS_FOLDER = Path("results")

OUTPUT_JSON = RESULTS_FOLDER / "experiment_summary.json"
OUTPUT_CSV = RESULTS_FOLDER / "experiment_summary.csv"


EXPERIMENTS = {
    1: {
        "file": "comparison_results.json",
        "approach": "Original scoring rubric"
    },
    2: {
        "file": "comparison_results_v2.json",
        "approach": "Improved scoring rubric"
    },
    3: {
        "file": "comparison_results_v3.json",
        "approach": "Refined evaluator prompt"
    },
    4: {
        "file": "comparison_results_v4.json",
        "approach": "Targeted rubric calibration"
    },
    5: {
        "file": "comparison_results_v5.json",
        "approach": "Requirement-level evidence assessment"
    },
    6: {
        "file": "comparison_results_v6.json",
        "approach": "Partial-credit calibration"
    }
}


def load_experiment_results():

    experiments = []

    for run_number, config in EXPERIMENTS.items():

        file_path = RESULTS_FOLDER / config["file"]

        with open(file_path, "r", encoding="utf-8") as file:
            data = json.load(file)

        statistics = data["benchmark_statistics"]
        disagreement_report = data["disagreement_report"]

        experiments.append({
            "run": run_number,
            "approach": config["approach"],
            "evaluation_pairs": statistics["total_evaluation_pairs"],
            "dimension_comparisons": statistics["total_dimension_comparisons"],
            "exact_matches": statistics["exact_dimension_matches"],
            "agreement_percentage": statistics[
                "overall_exact_agreement_percentage"
            ],
            "mean_absolute_error": statistics[
                "overall_mean_absolute_error"
            ],
            "disagreements": disagreement_report["total_disagreements"]
        })

    return experiments


def add_baseline_comparison(experiments):

    baseline = experiments[0]

    for experiment in experiments:

        experiment["agreement_change_percentage_points"] = round(
            experiment["agreement_percentage"]
            - baseline["agreement_percentage"],
            2
        )

        experiment["mae_change"] = round(
            baseline["mean_absolute_error"]
            - experiment["mean_absolute_error"],
            2
        )

    return experiments


def save_json_report(experiments):

    report = {
        "project": "LLM Evaluation Benchmark",
        "report_type": "Consolidated Experiment Results",
        "total_experiments": len(experiments),
        "baseline_run": 1,
        "experiments": experiments,
        "limitations": [
            "The benchmark contains only six evaluation pairs.",
            "Each run contains 30 dimension-level comparisons.",
            "The same evaluation examples were reused across experiments.",
            "Results represent agreement with one human evaluation set.",
            "The findings should be treated as preliminary."
        ]
    }

    with open(OUTPUT_JSON, "w", encoding="utf-8") as file:
        json.dump(report, file, indent=4)

    print(f"JSON report saved: {OUTPUT_JSON}")


def save_csv_report(experiments):

    fieldnames = list(experiments[0].keys())

    with open(
        OUTPUT_CSV,
        "w",
        newline="",
        encoding="utf-8"
    ) as file:

        writer = csv.DictWriter(file, fieldnames=fieldnames)

        writer.writeheader()
        writer.writerows(experiments)

    print(f"CSV report saved: {OUTPUT_CSV}")


def main():

    experiments = load_experiment_results()

    experiments = add_baseline_comparison(experiments)

    save_json_report(experiments)
    save_csv_report(experiments)

    print("\nCONSOLIDATED EXPERIMENT SUMMARY")
    print("-" * 65)

    for experiment in experiments:

        print(
            f"Run {experiment['run']} | "
            f"Agreement: {experiment['agreement_percentage']}% | "
            f"MAE: {experiment['mean_absolute_error']} | "
            f"Disagreements: {experiment['disagreements']}"
        )

    print("\nReport generation completed!")


if __name__ == "__main__":
    main()
