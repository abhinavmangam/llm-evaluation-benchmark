# LLM Evaluation Benchmark

An experimental benchmark for evaluating AI-generated responses using structured scoring rubrics, human evaluation, requirement-level evidence assessment, and automated comparison.

## Project Overview

This project explores how consistently an LLM can evaluate candidate responses against predefined evaluation criteria.

It combines:
- Human evaluation with dimension-level justifications.
- Gemini-powered automated evaluation.
- Five-dimensional scoring.
- Requirement-level evidence assessment.
- Automated evaluator comparison.
- Agreement and Mean Absolute Error (MAE) analysis.

The goal is to investigate evaluation consistency, identify scoring disagreements, and improve rubric calibration through controlled experiments.

## Evaluation Framework

Each candidate response is evaluated across five dimensions:

| Dimension | Description |
|---|---|
| Factual Accuracy | Correctness of factual claims |
| Instruction Following | Compliance with explicit instructions |
| Relevance | Alignment with the original prompt |
| Completeness | Coverage of requested information |
| Clarity | Understandability and communication quality |

Each dimension receives a score from 1 to 5, accompanied by a written justification.

## Experimental Results

Six experimental runs were conducted using the same six candidate responses and human evaluation baseline.

| Run | Approach | Exact Agreement | MAE |
|---|---|---:|---:|
| 1 | Original scoring rubric | 83.33% | 0.27 |
| 2 | Improved scoring rubric | 86.67% | 0.17 |
| 3 | Refined evaluator prompt | 86.67% | 0.17 |
| 4 | Targeted rubric calibration | 93.33% | 0.10 |
| 5 | Requirement-level evidence assessment | 90.00% | 0.13 |
| 6 | Partial-credit calibration | 96.67% | 0.07 |

**Best observed result:** Run 6 achieved 96.67% exact agreement (29 of 30 dimension-level comparisons) and an MAE of 0.07.

These are preliminary results from a small benchmark, not evidence of general LLM evaluation reliability.

## Visualizations

### Exact Agreement

![Exact Agreement](visualizations/exact_agreement.png)

### Mean Absolute Error

![Mean Absolute Error](visualizations/mean_absolute_error.png)

### Evaluation Disagreements

![Evaluation Disagreements](visualizations/disagreements.png)

## Requirement-Level Evidence Assessment

A separate requirement inventory identifies individual expectations for each prompt.

The evaluator assesses each requirement as:

- `met`
- `partially_met`
- `not_met`

Each assessment includes evidence from the candidate response.

A Python validation layer checks requirement IDs, statuses, missing assessments, and evidence fields. It also calculates overall and dimension-level coverage.

This provides additional traceability beyond aggregate scoring.

## Technology Stack

- Python
- Google Gemini API (`google-genai`)
- JSON
- Matplotlib
- unittest
- python-dotenv

## Project Structure

```text
llm-evaluation-benchmark/
├── data/
│   ├── prompts.json
│   └── requirements.json
├── evaluation_rubrics/
│   ├── scoring_rubric.json
│   ├── scoring_rubric_v2.json
│   ├── scoring_rubric_v3.json
│   └── scoring_rubric_v4.json
├── results/
│   ├── human_evaluations_v2.json
│   ├── ai_evaluations_v5.json
│   ├── ai_evaluations_v6.json
│   ├── comparison_results_v6.json
│   ├── experiment_summary.json
│   └── experiment_summary.csv
├── src/
│   ├── ai_evaluator.py
│   ├── ai_evaluator_v3.py
│   ├── ai_evaluator_v4.py
│   ├── ai_evaluator_v5.py
│   ├── ai_evaluator_v6.py
│   ├── requirement_checker.py
│   ├── scoring_engine.py
│   ├── human_evaluation.py
│   └── compare_evaluations.py
├── tests/
├── visualizations/
│   ├── exact_agreement.png
│   ├── mean_absolute_error.png
│   └── disagreements.png
├── .env
├── .gitignore
├── requirements.txt
└── README.md
```

## Limitations

- The benchmark contains only three prompts and six candidate responses.
- Each run contains 30 dimension-level comparisons.
- The same examples were reused across all six experiments.
- Human evaluation was performed by one evaluator.
- Agreement with the human baseline does not establish objective correctness.
- The remaining disagreement demonstrates that partial-credit calibration still requires investigation.

## Future Improvements

- Expand the benchmark with more prompts and response categories.
- Introduce multiple independent human evaluators.
- Measure inter-human agreement.
- Test across multiple LLMs.
- Add larger-scale evaluation datasets.
- Investigate evaluator consistency across repeated runs.

## Running the Project

Clone the repository and create a virtual environment:

```bash
python -m venv .venv
```

Activate it on Windows:

```powershell
.venv\Scripts\Activate.ps1
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Create a `.env` file containing your Gemini API key:

```text
GEMINI_API_KEY=your_api_key
```

Run the final evaluator:

```bash
python src/ai_evaluator_v6.py
```

Run the experiment comparison:

```bash
python src/compare_evaluations_v6.py
```

Generate the consolidated report:

```bash
python src/build_experiment_report.py
```

Generate visualizations:

```bash
python src/plot_experiment_results.py
```

## Author

**Abhinav Mangam**

GitHub: [abhinavmangam](https://github.com/abhinavmangam)