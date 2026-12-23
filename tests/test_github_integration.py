import io
import json
import unittest
from pathlib import Path
from unittest.mock import Mock
from urllib.error import HTTPError

from github_integration import bundle, endpoint, fetch_pull, provenance
from reviewkit.core import ReviewError

ROOT = Path(__file__).resolve().parents[1]
REPO = "owner/public-project"
PAYLOAD = {
    "number": 4,
    "base": {"repo": {"full_name": REPO, "private": False}},
    "head": {"sha": "a" * 40},
    "merge_commit_sha": "b" * 40,
    "merged": True, "state": "closed",
    "merged_at": "2026-01-01T00:00:00Z",
}


def mock_api(payload):
    client = Mock()
    client.open.return_value = io.BytesIO(json.dumps(payload).encode("utf-8"))
    return client


class GitHubIntegrationTests(unittest.TestCase):
    def test_explicit_get_url_and_no_authentication(self):
        client = mock_api(PAYLOAD)
        self.assertEqual(fetch_pull(REPO, 4, client), PAYLOAD)
        request = client.open.call_args.args[0]
        self.assertEqual(request.full_url, "https://api.github.com/repos/owner/public-project/pulls/4")
        self.assertEqual(request.get_method(), "GET")
        self.assertIsNone(request.get_header("Authorization"))

    def test_reject_other_hosts_and_path_traversal(self):
        for name in ["https://example.com", "owner/..", "../repo", "owner/repo/x"]:
            with self.assertRaises(ReviewError):
                endpoint(name, 1)

    def test_provenance(self):
        result = provenance(REPO, 4, PAYLOAD)
        self.assertTrue(result["merged"])
        self.assertEqual(result["merge_sha"], "b" * 40)
        with self.assertRaises(ReviewError):
            provenance("other/repo", 4, PAYLOAD)

    def test_block_private_response(self):
        private = {**PAYLOAD, "base": {"repo": {"full_name": REPO, "private": True}}}
        with self.assertRaises(ReviewError):
            provenance(REPO, 4, private)

    def test_open_pr_does_not_claim_a_merge(self):
        output = provenance(REPO, 4, {**PAYLOAD, "merged": False, "state": "open"})
        self.assertIsNone(output["merge_sha"])

    def test_http_errors(self):
        client = Mock()
        client.open.side_effect = HTTPError("", 403, "Limit", {}, None)
        with self.assertRaisesRegex(ReviewError, "HTTP 403"):
            fetch_pull(REPO, 4, client)

    def test_gate_and_provenance_bundle(self):
        output = bundle(REPO, 4, ROOT / "examples/plan.json", ROOT / "examples/results-fail.json",
                        mock_api(PAYLOAD))
        self.assertTrue(output["pull_request"]["merged"])
        self.assertEqual(output["review_gate"]["blockers"], {"unexpected_allow": 1})
        self.assertEqual(output["evidence_binding"], "reviewer_supplied_not_verified_against_commit")
