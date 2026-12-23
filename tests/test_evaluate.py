import unittest
from reviewkit.core import ReviewError

CASE = {"case_id": "A", "principal": "reader", "resource": "record", "action": "read", "expected": "deny"}
RESULT = {"case_id": "A", "observed": "allow"}
from reviewkit.commands.evaluate import summarize
from reviewkit.core import assess

class EvaluationTests(unittest.TestCase):
    def test_unexpected_allow(self):
        review = summarize(assess([CASE], [RESULT]))
        self.assertEqual(review["summary"], {"unexpected_allow": 1})
        self.assertEqual(review["total"], 1)

    def test_empty(self):
        self.assertEqual(summarize(assess([], []))["summary"], {})

