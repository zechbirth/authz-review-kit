import unittest
from reviewkit.core import ReviewError

CASE = {"case_id": "A", "principal": "reader", "resource": "record", "action": "read", "expected": "deny"}
RESULT = {"case_id": "A", "observed": "allow"}
from xml.etree import ElementTree as ET
from reviewkit.commands.junit import render
from reviewkit.core import assess

class JunitTests(unittest.TestCase):
    def test_failure_skip_error(self):
        review = assess([CASE,{**CASE,"case_id":"B"}], [RESULT, {"case_id":"orphan","observed":"allow"}])
        suite = ET.fromstring(render(review))
        self.assertEqual(suite.attrib["failures"], "1")
        self.assertEqual(suite.attrib["skipped"], "1")
        self.assertEqual(suite.attrib["errors"], "1")
        self.assertEqual(suite.attrib["tests"], "3")

