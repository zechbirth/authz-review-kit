import unittest
from reviewkit.core import ReviewError

CASE = {"case_id": "A", "principal": "reader", "resource": "record", "action": "read", "expected": "deny"}
RESULT = {"case_id": "A", "observed": "allow"}
from io import StringIO
from reviewkit.commands.import_csv import import_rows

class ImportTests(unittest.TestCase):
    def test_allowlist(self):
        self.assertEqual(import_rows(StringIO("case_id,observed,note\nA,deny,secret\n")), [{"case_id":"A","observed":"deny"}])

    def test_duplicate(self):
        with self.assertRaises(ReviewError):
            import_rows(StringIO("case_id,observed\nA,allow\nA,deny\n"))

