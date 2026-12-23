from collections import defaultdict
from reviewkit.core import load_assessment, write_json


def coverage(report, dimension):
    grouped = defaultdict(lambda: {"planned": 0, "executed": 0, "passed": 0})
    for record in report["cases"]:
        counts = grouped[record[dimension]]
        counts["planned"] += 1
        counts["executed"] += int(record["status"] not in ("missing", "error"))
        counts["passed"] += int(record["status"] == "pass")
    return [{"group": key, **values, "coverage_pct": round(100 * values["executed"] / values["planned"], 2)}
            for key, values in sorted(grouped.items())]


def run(args):
    write_json(coverage(load_assessment(args.plan, args.results), args.by))


def register(subs):
    p = subs.add_parser("coverage", help="Summarize evidence coverage")
    p.add_argument("plan")
    p.add_argument("results")
    p.add_argument("--by", choices=("principal", "resource", "action"), default="principal")
    p.set_defaults(run=run)

