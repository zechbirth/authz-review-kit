from collections import Counter
from reviewkit.core import load_assessment, write_json


def gate(report):
    counts = Counter(r["status"] for r in report["cases"])
    blockers = {k: v for k, v in counts.items() if k != "pass"}
    if report["unplanned_result_ids"]:
        blockers["unplanned"] = len(report["unplanned_result_ids"])
    if not report["cases"]:
        blockers["empty_plan"] = 1
    return {"passed": not blockers, "blockers": blockers, "counts": dict(counts)}


def run(args):
    output = gate(load_assessment(args.plan, args.results))
    write_json(output)
    return 0 if output["passed"] else 1


def register(subs):
    p = subs.add_parser("gate", help="Return nonzero when authorization evidence is incomplete or mismatched")
    p.add_argument("plan")
    p.add_argument("results")
    p.set_defaults(run=run)

