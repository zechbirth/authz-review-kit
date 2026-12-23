import unittest
from reviewkit.core import ReviewError

CASE = {"case_id": "A", "principal": "reader", "resource": "record", "action": "read", "expected": "deny"}
RESULT = {"case_id": "A", "observed": "allow"}
from reviewkit.commands.policy_plan import generate

class MatrixTests(unittest.TestCase):
    def test_default_deny(self):
        cases = generate({"principals":["reader","admin"],"resources":["doc"],"actions":["delete"],"allow":[["admin","doc","delete"]]})
        self.assertEqual([c["expected"] for c in cases], ["deny","allow"])

    def test_unknown_rule(self):
        with self.assertRaises(ReviewError):
            generate({"principals":["reader"],"resources":["doc"],"actions":["read"],"allow":[["admin","doc","read"]]})

