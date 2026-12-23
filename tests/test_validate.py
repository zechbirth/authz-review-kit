import unittest
from reviewkit.core import ReviewError

CASE = {"case_id": "A", "principal": "reader", "resource": "record", "action": "read", "expected": "deny"}
RESULT = {"case_id": "A", "observed": "allow"}
from reviewkit.commands.validate import validate

class ValidationTests(unittest.TestCase):
    def test_valid(self):
        self.assertEqual(validate("plan", [CASE])["record_count"], 1)
        self.assertTrue(validate("results", [])["valid"])

    def test_invalid_decision(self):
        with self.assertRaises(ReviewError):
            validate("results", [{"case_id":"A","observed":"unknown"}])

