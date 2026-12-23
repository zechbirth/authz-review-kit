import unittest
from reviewkit.core import ReviewError

CASE = {"case_id": "A", "principal": "reader", "resource": "record", "action": "read", "expected": "deny"}
RESULT = {"case_id": "A", "observed": "allow"}
from reviewkit.commands.filter_plan import select_cases

class FilterTests(unittest.TestCase):
    def test_combined(self):
        second = {**CASE, "case_id":"B", "principal":"admin", "expected":"allow"}
        self.assertEqual(select_cases([CASE, second], principal="reader", expected="deny"), [CASE])
        self.assertEqual(select_cases([CASE, second], action="write"), [])

