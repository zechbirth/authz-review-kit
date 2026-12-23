"""Read-only GitHub PR provenance for a locally evaluated authorization review."""
import argparse
import json
import re
import sys
from urllib.error import HTTPError, URLError
from urllib.request import Request, build_opener, HTTPRedirectHandler

from reviewkit.core import ReviewError, load_assessment, write_json
from reviewkit.commands.gate import gate

MAX_RESPONSE = 2 * 1024 * 1024
SEGMENT = re.compile(r"[A-Za-z0-9_.-]+\Z")
HASH = re.compile(r"(?:[0-9a-f]{40}|[0-9a-f]{64})\Z")


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def endpoint(repository, number):
    parts = repository.split("/")
    if len(parts) != 2 or any(not SEGMENT.fullmatch(part) or part in (".", "..") for part in parts):
        raise ReviewError("Repository must be owner/name")
    if not isinstance(number, int) or isinstance(number, bool) or number < 1:
        raise ReviewError("Pull request number must be positive")
    return f"https://api.github.com/repos/{parts[0]}/{parts[1]}/pulls/{number}"


def fetch_pull(repository, number, opener=None):
    url = endpoint(repository, number)
    request = Request(url, headers={
        "Accept": "application/vnd.github+json",
        "User-Agent": "Authz-Review-Kit",
        "X-GitHub-Api-Version": "2022-11-28",
    }, method="GET")
    client = opener if opener is not None else build_opener(NoRedirect())
    try:
        with client.open(request, timeout=10) as response:
            raw = response.read(MAX_RESPONSE + 1)
        if len(raw) > MAX_RESPONSE:
            raise ReviewError("GitHub API response exceeds size limit")
        return json.loads(raw)
    except HTTPError as exc:
        raise ReviewError(f"GitHub API returned HTTP {exc.code}; verify public access and rate limits") from exc
    except (URLError, TimeoutError, UnicodeError, json.JSONDecodeError) as exc:
        raise ReviewError("Unable to read GitHub API response") from exc


def provenance(repository, number, payload):
    endpoint(repository, number)
    try:
        if (payload["number"] != number or payload["base"]["repo"]["full_name"].lower() != repository.lower()
                or payload["base"]["repo"]["private"] is not False):
            raise ReviewError("API response does not match the requested public pull request")
        head = payload["head"]["sha"]
        merge = payload.get("merge_commit_sha")
        if not isinstance(head, str) or not HASH.fullmatch(head):
            raise ReviewError("Invalid PR head commit SHA")
        if merge is not None and (not isinstance(merge, str) or not HASH.fullmatch(merge)):
            raise ReviewError("Invalid PR merge commit SHA")
        merged = payload["merged"]
        state = payload["state"]
        if not isinstance(merged, bool) or state not in ("open", "closed"):
            raise ReviewError("Invalid PR state")
        return {
            "repository": repository,
            "pull_request": number,
            "url": f"https://github.com/{repository}/pull/{number}",
            "state": state,
            "merged": merged,
            "head_sha": head,
            "merge_sha": merge if merged else None,
            "merged_at": payload.get("merged_at") if merged else None,
        }
    except (KeyError, TypeError, AttributeError) as exc:
        raise ReviewError("Unexpected GitHub pull request response") from exc


def bundle(repository, number, plan_path, results_path, opener=None):
    review = gate(load_assessment(plan_path, results_path))
    pr = provenance(repository, number, fetch_pull(repository, number, opener))
    return {"pull_request": pr, "review_gate": review,
            "evidence_binding": "reviewer_supplied_not_verified_against_commit"}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("repository", help="Public GitHub repository (owner/name)")
    parser.add_argument("number", type=int, help="Pull request number")
    parser.add_argument("plan", help="Local review plan JSON")
    parser.add_argument("results", help="Local observed results JSON")
    args = parser.parse_args(argv)
    try:
        output = bundle(args.repository, args.number, args.plan, args.results)
        write_json(output)
        return 0 if output["review_gate"]["passed"] else 1
    except (ReviewError, OSError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
