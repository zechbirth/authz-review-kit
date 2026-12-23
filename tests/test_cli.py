import json
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def command(*args):
    return subprocess.run([sys.executable, "-m", "reviewkit", *args], cwd=ROOT,
                          text=True, capture_output=True, check=False)


class CliTests(unittest.TestCase):
    def test_policy_fixture(self):
        run = command("policy-plan", "examples/policy.json")
        self.assertEqual(run.returncode, 0, run.stderr)
        self.assertEqual(json.loads(run.stdout), json.loads((ROOT / "examples/plan.json").read_text()))

    def test_gate_exit_codes(self):
        success = command("gate", "examples/plan.json", "examples/results-pass.json")
        failure = command("gate", "examples/plan.json", "examples/results-fail.json")
        self.assertEqual(success.returncode, 0, success.stderr)
        self.assertEqual(failure.returncode, 1, failure.stderr)
        self.assertTrue(json.loads(success.stdout)["passed"])
        self.assertEqual(json.loads(failure.stdout)["blockers"], {"unexpected_allow": 1})

    def test_evaluate_and_invalid_path(self):
        ok = command("evaluate", "examples/plan.json", "examples/results-fail.json")
        self.assertEqual(ok.returncode, 0, ok.stderr)
        self.assertEqual(json.loads(ok.stdout)["summary"], {"pass": 3, "unexpected_allow": 1})
        invalid = command("validate", "plan", "examples/not-present.json")
        self.assertEqual(invalid.returncode, 2)
