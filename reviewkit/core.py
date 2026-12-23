"""Shared JSON contracts for manual, authorized authorization reviews."""
import json
from pathlib import Path

EXPECTED = frozenset(("allow", "deny"))
OBSERVED = EXPECTED | {"error", "not_run"}
PLAN_FIELDS = ("case_id", "principal", "resource", "action", "expected")
RESULT_FIELDS = ("case_id", "observed")


class ReviewError(ValueError):
    """Input failed the review contract."""


def read_json(path):
    try:
        return json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        raise ReviewError(f"Could not load JSON: {path}") from exc


def write_json(value):
    print(json.dumps(value, indent=2, ensure_ascii=False))


def records(value, fields, decision_key, decisions):
    if not isinstance(value, list):
        raise ReviewError("Expected a JSON array of records")
    checked, ids = [], set()
    for index, item in enumerate(value, 1):
        if not isinstance(item, dict):
            raise ReviewError(f"Record {index} must be an object")
        for field in fields:
            if not isinstance(item.get(field), str) or not item[field].strip():
                raise ReviewError(f"Record {index}: missing or invalid {field}")
        if item[decision_key] not in decisions:
            raise ReviewError(f"Record {index}: invalid {decision_key}")
        if item["case_id"] in ids:
            raise ReviewError(f"Record {index}: duplicate case_id")
        ids.add(item["case_id"])
        checked.append({field: item[field] for field in fields})
    return checked


def plan(value):
    return records(value, PLAN_FIELDS, "expected", EXPECTED)


def results(value):
    return records(value, RESULT_FIELDS, "observed", OBSERVED)


def assess(planned, observed):
    """Assess an expected case against evidence; never infer authorization from HTTP alone."""
    cases, observations = plan(planned), results(observed)
    by_id = {r["case_id"]: r["observed"] for r in observations}
    output = []
    for case in cases:
        actual = by_id.get(case["case_id"], "not_run")
        if actual == "not_run":
            status = "missing"
        elif actual == "error":
            status = "error"
        elif actual == case["expected"]:
            status = "pass"
        elif case["expected"] == "deny":
            status = "unexpected_allow"
        else:
            status = "unexpected_deny"
        output.append({**case, "observed": actual, "status": status})
    orphaned = sorted(set(by_id) - {c["case_id"] for c in cases})
    return {"cases": output, "unplanned_result_ids": orphaned}


def load_assessment(plan_path, results_path):
    return assess(read_json(plan_path), read_json(results_path))
