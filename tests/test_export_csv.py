import unittest
from reviewkit.core import ReviewError

CASE = {"case_id": "A", "principal": "reader", "resource": "record", "action": "read", "expected": "deny"}
RESULT = {"case_id": "A", "observed": "allow"}
from io import StringIO
from reviewkit.commands.export_csv import export_rows, safe_cell

class ExportTests(unittest.TestCase):
    def test_headers_and_blank(self):
        buf = StringIO()
        export_rows([CASE], buf)
        self.assertIn("case_id,principal,resource,action,expected,observed\n", buf.getvalue())
        self.assertIn("A,reader,record,read,deny,\n", buf.getvalue())

    def test_formula(self):
        self.assertEqual(safe_cell("=1+2"), "'=1+2")
        self.assertEqual(safe_cell("reader"), "reader")

