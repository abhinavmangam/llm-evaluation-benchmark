
import unittest

from src.scoring_engine import (
    validate_score,
    calculate_average,
    compare_evaluators
)


class TestScoringEngine(unittest.TestCase):

    def test_valid_score(self):
        self.assertTrue(validate_score(5))

    def test_invalid_score_below_range(self):
        with self.assertRaises(ValueError):
            validate_score(0)

    def test_invalid_score_above_range(self):
        with self.assertRaises(ValueError):
            validate_score(6)

    def test_calculate_average(self):
        scores = [1, 3, 5]
        self.assertEqual(calculate_average(scores), 3.0)

    def test_empty_scores(self):
        with self.assertRaises(ValueError):
            calculate_average([])

    def test_evaluator_agreement(self):
        result = compare_evaluators(4, 4)
        self.assertTrue(result["agreement"])

    def test_evaluator_disagreement(self):
        result = compare_evaluators(4, 2)
        self.assertFalse(result["agreement"])
        self.assertEqual(result["score_difference"], 2)


if __name__ == "__main__":
    unittest.main()
