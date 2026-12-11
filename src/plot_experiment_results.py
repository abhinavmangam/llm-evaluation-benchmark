
import json
from pathlib import Path

import matplotlib.pyplot as plt


# Load consolidated experiment data
report_path = Path("results/experiment_summary.json")

with open(report_path, "r", encoding="utf-8") as file:
    report = json.load(file)

experiments = report["experiments"]

# Extract chart data
runs = [
    f"Run {item['run']}"
    for item in experiments
]

agreement = [
    item["agreement_percentage"]
    for item in experiments
]

# Create chart
plt.figure(figsize=(10, 6))

plt.plot(
    runs,
    agreement,
    marker="o",
    linewidth=2
)

plt.title("Exact Agreement Across Six Experiments")
plt.xlabel("Experiment")
plt.ylabel("Exact Agreement (%)")

plt.ylim(0, 100)
plt.grid(True)

# Label each data point
for index, value in enumerate(agreement):
    plt.annotate(
        f"{value}%",
        (index, value),
        textcoords="offset points",
        xytext=(0, 10),
        ha="center"
    )

plt.tight_layout()

# Save chart
output_path = Path(
    "visualizations/exact_agreement.png"
)

plt.savefig(output_path, dpi=300)

plt.show()

print(f"Chart saved to: {output_path}")


# Extract MAE data
mae = [
    item["mean_absolute_error"]
    for item in experiments
]

# Create MAE chart
plt.figure(figsize=(10, 6))

plt.plot(
    runs,
    mae,
    marker="o",
    linewidth=2
)

plt.title("Mean Absolute Error Across Six Experiments")
plt.xlabel("Experiment")
plt.ylabel("Mean Absolute Error")

plt.grid(True)

for index, value in enumerate(mae):
    plt.annotate(
        f"{value:.2f}",
        (index, value),
        textcoords="offset points",
        xytext=(0, 10),
        ha="center"
    )

plt.tight_layout()

output_path = Path(
    "visualizations/mean_absolute_error.png"
)

plt.savefig(output_path, dpi=300)
plt.show()

print(f"MAE chart saved to: {output_path}")


# Extract disagreement counts
disagreements = [
    item["disagreements"]
    for item in experiments
]

# Create disagreement chart
plt.figure(figsize=(10, 6))

plt.bar(
    runs,
    disagreements
)

plt.title("Evaluation Disagreements Across Six Experiments")
plt.xlabel("Experiment")
plt.ylabel("Number of Disagreements")

plt.grid(axis="y")

for index, value in enumerate(disagreements):
    plt.text(
        index,
        value + 0.1,
        str(value),
        ha="center"
    )

plt.tight_layout()

output_path = Path(
    "visualizations/disagreements.png"
)

plt.savefig(output_path, dpi=300)
plt.show()

print(f"Disagreement chart saved to: {output_path}")
