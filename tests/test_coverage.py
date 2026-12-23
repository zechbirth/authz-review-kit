import unittest
from reviewkit.core import ReviewError

CASE = {"case_id": "A", "principal": "reader", "resource": "record", "action": "read", "expected": "deny"}
RESULT = {"case_id": "A", "observed": "allow"}
from reviewkit.commands.coverage import coverage
from reviewkit.core import assess

class CoverageTests(unittest.TestCase):
    def test_partial_execution(self):
        other = {**CASE, "case_id": "B"}
        group = coverage(assess([CASE, other], [RESULT]), "principal")[0]
        self.assertEqual(group, {"group":"reader","planned":2,"executed":1,"passed":0,"coverage_pct":50.0})

