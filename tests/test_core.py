import unittest
from reviewkit.core import assess, plan, results, ReviewError


def case(case_id="a", expected="deny"):
    return dict(case_id=case_id, principal="viewer", resource="record", action="read", expected=expected)


class CoreTests(unittest.TestCase):
    def test_denied_case_and_orphan(self):
        report = assess([case()], [{"case_id": "a", "observed": "allow"}, {"case_id": "orphan", "observed": "deny"}])
        self.assertEqual(report["cases"][0]["status"], "unexpected_allow")
        self.assertEqual(report["unplanned_result_ids"], ["orphan"])

    def test_missing_and_error_are_not_passes(self):
        report = assess([case("a"), case("b")], [{"case_id": "b", "observed": "error"}])
        self.assertEqual([r["status"] for r in report["cases"]], ["missing", "error"])

    def test_duplicate_or_invalid_is_rejected(self):
        with self.assertRaises(ReviewError):
            plan([case(), case()])
        with self.assertRaises(ReviewError):
            results([dict(case_id="a", observed="maybe")])

    def test_strip_unknown_fields(self):
        self.assertNotIn("token", results([dict(case_id="a", observed="allow", token="secret")])[0])


if __name__ == "__main__":
    unittest.main()
