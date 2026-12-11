
import unittest

from requirement_checker import (
    load_requirements,
    validate_assessments,
    calculate_coverage
)


REQUIREMENTS_PATH = "data/requirements.json"


class TestRequirementChecker(unittest.TestCase):

    def setUp(self):
        self.requirements = load_requirements(REQUIREMENTS_PATH)
        self.prompt_id = "PROMPT_002"
        self.assessments = [
            {
                "requirement_id": "REQ_002",
                "status": "not_met",
                "evidence": "The response does not use bullet points."
            },
            {
                "requirement_id": "REQ_003",
                "status": "met",
                "evidence": "The response describes lists as ordered collections."
            },
            {
                "requirement_id": "REQ_004",
                "status": "met",
                "evidence": "The response correctly states that lists are mutable."
            }
        ]

    def test_valid_assessments(self):
        validated = validate_assessments(
            self.requirements,
            self.prompt_id,
            self.assessments
        )

        self.assertEqual(len(validated), 3)

    def test_missing_assessment(self):
        incomplete = self.assessments[:-1]

        with self.assertRaises(ValueError):
            validate_assessments(
                self.requirements,
                self.prompt_id,
                incomplete
            )

    def test_duplicate_assessment(self):
        duplicate = self.assessments + [self.assessments[0]]

        with self.assertRaises(ValueError):
            validate_assessments(
                self.requirements,
                self.prompt_id,
                duplicate
            )

    def test_unexpected_requirement_id(self):
        invalid = self.assessments.copy()

        invalid[0] = {
            "requirement_id": "REQ_999",
            "status": "met",
            "evidence": "Some evidence."
        }

        with self.assertRaises(ValueError):
            validate_assessments(
                self.requirements,
                self.prompt_id,
                invalid
            )

    def test_invalid_status(self):
        invalid = self.assessments.copy()

        invalid[0] = {
            **invalid[0],
            "status": "unknown"
        }

        with self.assertRaises(ValueError):
            validate_assessments(
                self.requirements,
                self.prompt_id,
                invalid
            )

    def test_missing_evidence(self):
        invalid = self.assessments.copy()

        invalid[0] = {
            **invalid[0],
            "evidence": ""
        }

        with self.assertRaises(ValueError):
            validate_assessments(
                self.requirements,
                self.prompt_id,
                invalid
            )

    def test_coverage_calculation(self):
        validated = validate_assessments(
            self.requirements,
            self.prompt_id,
            self.assessments
        )

        results = calculate_coverage(validated)

        self.assertEqual(results["total_requirements"], 3)
        self.assertEqual(results["met"], 2)
        self.assertEqual(results["not_met"], 1)
        self.assertEqual(results["coverage_percentage"], 66.67)


if __name__ == "__main__":
    unittest.main()
