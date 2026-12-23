import unittest
from reviewkit.core import ReviewError

CASE = {"case_id": "A", "principal": "reader", "resource": "record", "action": "read", "expected": "deny"}
RESULT = {"case_id": "A", "observed": "allow"}
from reviewkit.commands.markdown import render
from reviewkit.core import assess

class MarkdownTests(unittest.TestCase):
    def test_summary_and_escaping(self):
        output = render(assess([{**CASE,"resource":"a|b<script>"}], [RESULT]))
        self.assertIn("unexpected_allow", output)
        self.assertIn("a&#124;b&lt;script&gt;", output)
        self.assertNotIn("<script>", output)

