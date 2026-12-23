import unittest
from reviewkit.core import ReviewError

CASE = {"case_id": "A", "principal": "reader", "resource": "record", "action": "read", "expected": "deny"}
RESULT = {"case_id": "A", "observed": "allow"}
from reviewkit.commands.redact import redact

class RedactTests(unittest.TestCase):
    def test_nested(self):
        source = {"items":[{"Access_Token":"secret", "status":"deny"}],"cookie":"abc"}
        self.assertEqual(redact(source), {"items":[{"Access_Token":"[REDACTED]", "status":"deny"}],"cookie":"[REDACTED]"})
        self.assertEqual(source["cookie"], "abc")

    def test_no_free_text_claim(self):
        self.assertEqual(redact({"note":"token in free text"}), {"note":"token in free text"})

