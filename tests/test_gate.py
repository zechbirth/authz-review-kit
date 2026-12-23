import unittest
from reviewkit.core import ReviewError

CASE = {"case_id": "A", "principal": "reader", "resource": "record", "action": "read", "expected": "deny"}
RESULT = {"case_id": "A", "observed": "allow"}
from reviewkit.commands.gate import gate
from reviewkit.core import assess

class GateTests(unittest.TestCase):
    def test_fail_closed(self):
        self.assertFalse(gate(assess([], []))["passed"])
        self.assertFalse(gate(assess([CASE], []))["passed"])
        self.assertFalse(gate(assess([CASE], [RESULT]))["passed"])

    def test_pass(self):
        self.assertTrue(gate(assess([CASE], [{"case_id":"A","observed":"deny"}]))["passed"])

