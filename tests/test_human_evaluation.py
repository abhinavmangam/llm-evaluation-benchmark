
import unittest

from src.human_evaluation import validate_evaluation


class TestHumanEvaluation(unittest.TestCase):

    def setUp(self):
        self.evaluation = {
            "evaluation_id": "HUMAN_TEST_001",
            "prompt_id": "PROMPT_001",
            "model_id": "model_a",
            "evaluator_type": "human",
            "scores": {
                "factual_accuracy": 1,
                "instruction_following": 5,
                "relevance": 5,
                "completeness": 5,
                "clarity": 5
            },
            "justifications": {
                "factual_accuracy": "The answer contains a factual error.",
                "instruction_following": "It answers the question directly.",
                "relevance": "It addresses the requested topic.",
                "completeness": "It provides a direct answer.",
                "clarity": "The sentence is easy to understand."
            }
        }

    def test_valid_evaluation(self):
        self.assertTrue(validate_evaluation(self.evaluation))

    def test_missing_dimension_justification(self):
        evaluation = self.evaluation.copy()
        evaluation["justifications"] = self.evaluation[
            "justifications"
        ].copy()
        del evaluation["justifications"]["clarity"]

        with self.assertRaises(ValueError):
            validate_evaluation(evaluation)

    def test_empty_justification(self):
        evaluation = self.evaluation.copy()
        evaluation["justifications"] = self.evaluation[
            "justifications"
        ].copy()
        evaluation["justifications"]["clarity"] = ""

        with self.assertRaises(ValueError):
            validate_evaluation(evaluation)


if __name__ == "__main__":
    unittest.main()
