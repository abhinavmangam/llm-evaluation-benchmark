
import sys
import unittest
from pathlib import Path

# Make the src folder available for imports
PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from ai_evaluator import validate_ai_evaluation


class TestAIEvaluator(unittest.TestCase):

    def setUp(self):
        """Create a valid sample evaluation for testing."""

        self.evaluation = {
            "prompt_id": "PROMPT_001",
            "model_id": "model_a",
            "evaluator_type": "ai",
            "scores": {
                "factual_accuracy": {
                    "score": 1,
                    "justification": "The answer gives the wrong capital."
                },
                "instruction_following": {
                    "score": 5,
                    "justification": "The response addresses the question."
                },
                "relevance": {
                    "score": 5,
                    "justification": "The response is relevant."
                },
                "completeness": {
                    "score": 5,
                    "justification": "The response provides an answer."
                },
                "clarity": {
                    "score": 5,
                    "justification": "The response is easy to understand."
                }
            }
        }

    def test_valid_evaluation(self):
        result = validate_ai_evaluation(
            self.evaluation, "PROMPT_001", "model_a"
        )
        self.assertTrue(result)

    def test_invalid_prompt_id(self):
        with self.assertRaises(ValueError):
            validate_ai_evaluation(
                self.evaluation, "PROMPT_002", "model_a"
            )

    def test_missing_dimension(self):
        del self.evaluation["scores"]["clarity"]

        with self.assertRaises(ValueError):
            validate_ai_evaluation(
                self.evaluation, "PROMPT_001", "model_a"
            )

    def test_score_above_five(self):
        self.evaluation["scores"]["factual_accuracy"]["score"] = 6

        with self.assertRaises(ValueError):
            validate_ai_evaluation(
                self.evaluation, "PROMPT_001", "model_a"
            )

    def test_boolean_score_rejected(self):
        self.evaluation["scores"]["factual_accuracy"]["score"] = True

        with self.assertRaises(ValueError):
            validate_ai_evaluation(
                self.evaluation, "PROMPT_001", "model_a"
            )

    def test_empty_justification(self):
        self.evaluation["scores"]["clarity"]["justification"] = "   "

        with self.assertRaises(ValueError):
            validate_ai_evaluation(
                self.evaluation, "PROMPT_001", "model_a"
            )


if __name__ == "__main__":
    unittest.main()
