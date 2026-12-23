import unittest
from reviewkit.core import ReviewError

CASE = {"case_id": "A", "principal": "reader", "resource": "record", "action": "read", "expected": "deny"}
RESULT = {"case_id": "A", "observed": "allow"}
from reviewkit.commands.compare_runs import compare

class ComparisonTests(unittest.TestCase):
    def test_regression_and_resolution(self):
        plan = [CASE]
        right = [{"case_id":"A","observed":"deny"}]
        self.assertEqual(compare(plan, right, [RESULT])["changes"][0]["change"],"regression")
        self.assertEqual(compare(plan, [RESULT], right)["changes"][0]["change"],"resolved")
        self.assertEqual(compare(plan, right, right)["changes"], [])

