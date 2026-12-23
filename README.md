# Authz Review Kit

A dependency-free, offline Python CLI for reviewing authorization evidence from systems you own or are explicitly authorized to assess. Transform an agreed access policy into manual test cases, record the actual decisions, compare them with the expected decisions, and report discrepancies.

**This is an evidence-review tool, not a vulnerability scanner.** The core CLI never sends requests or executes actions against targets. A human or a separate, authorized test harness must determine and record the actual access outcome.

## Quick start

Requirements: Python 3.10+; no third-party packages.

From the repository root:

```sh
python -m reviewkit --help
python -m reviewkit policy-plan examples/policy.json
python -m reviewkit evaluate examples/plan.json examples/results-fail.json
python -m reviewkit gate examples/plan.json examples/results-pass.json
python -m unittest discover -s tests -v
```

The failing fixture deliberately records a synthetic unexpected allow. The passing fixture satisfies the example permission matrix.

## Review workflow

1. Agree on principals, resources, actions and allowed combinations. Generate a default-deny plan with `policy-plan`.
2. Validate and optionally filter the plan. Export a CSV worksheet with `export-csv`, execute authorized tests and fill in the observed decision.
3. Import the completed CSV with `import-csv` (or create your own JSON results).
4. Compare expectations with observed access using `evaluate` and `coverage`. Investigate and resolve discrepancies.
5. Use `gate` to block a CI job if evidence is incomplete, unplanned or mismatched. Export reports with `markdown` and `junit`.

Use UTF-8 when saving JSON or CSV output. Prefer the generated stable case IDs; spreadsheet-bound fields beginning with formula-like characters are escaped on CSV export.

## Input contracts

Plan: a JSON array of objects, each containing a unique `case_id`, `principal`, `resource`, `action` and `expected` (`allow` or `deny`).

Results: a JSON array with unique `case_id` and `observed` (`allow`, `deny`, `error` or `not_run`). Do not infer authorization decisions from an HTTP status code alone. Determine whether the requested operation actually succeeded, including response content and relevant side effects.

Policies: an object with nonempty arrays `principals`, `resources`, `actions` and an optional `allow` list of three-element tuples represented as JSON arrays. Unlisted combinations are denied. Matrix generation is limited to 10,000 cases.

## Commands

| Command | Arguments | Description |
|---|---|---|
| `policy-plan` | policy.json | Generate expected cases from policy. |
| `validate` | plan\|results path.json | Validate schema and unique case IDs. |
| `filter-plan` | plan.json --principal / --resource / --action / --expected | Select review scope. |
| `export-csv` | plan.json | Render a manual-test worksheet. |
| `import-csv` | results.csv | Convert completed observations to JSON. |
| `evaluate` | plan.json results.json | Assess each case and summarize outcomes. |
| `coverage` | plan.json results.json --by principal\|resource\|action | Group completed evidence by dimension. |
| `compare-runs` | plan.json baseline.json candidate.json | Identify changed, regressed and resolved outcomes. |
| `markdown` | plan.json results.json | Generate a human-readable report. |
| `junit` | plan.json results.json | Generate JUnit XML. |
| `gate` | plan.json results.json | Fail closed on incomplete or mismatched evidence. |
| `redact` | input.json | Mask recognized sensitive JSON keys. |

Exit codes: 0 for successful processing; 1 when `gate` detects review blockers; 2 for invalid input or failed processing.

## Limitations and responsible use

- This tool does not prove that an application is secure or replace a threat model, independent authorization tests, or manual review of evidence.
- Reports contain identifiers from the supplied plan. Use synthetic or pseudonymous identifiers, and never commit real credentials, personal data or confidential evidence.
- The redaction command masks recognized JSON field names only. It cannot guarantee that free-form text, identifiers or unusual field names are safe to share.
- The gate checks completeness and policy consistency, not the validity or authenticity of externally recorded observations.

## Optional GitHub integration

The offline `reviewkit` commands remain unchanged. The separate `github_integration` module uses the official GitHub REST API to associate locally prepared review results with a public pull request and its commit information. It performs one read-only HTTPS GET against `api.github.com`, requires no API token, and never writes to GitHub.

```sh
python -m github_integration zechbirth/authz-review-kit 10 examples/plan.json examples/results-pass.json
```

The resulting JSON includes the repository, PR number, state, head SHA, merge SHA and review gate outcome. The evidence association is supplied by the reviewer; this does not prove that the observations were collected against the commit.

Public repositories only. GitHub rate limits and network availability apply. The integration fails closed on API errors or review blockers. Do not include private data in exported reports.

See [GitHub REST API: Get a pull request](https://docs.github.com/en/rest/pulls/pulls#get-a-pull-request).

## Development

Run `python -m unittest discover -s tests -v`. Command modules register with the CLI independently; the shared case contract is in `reviewkit/core.py`.
