from collections import Counter
from reviewkit.core import load_assessment, write_json


def summarize(report):
    counts = Counter(c["status"] for c in report["cases"])
    return {**report, "summary": dict(sorted(counts.items())), "total": len(report["cases"])}


def run(args):
    write_json(summarize(load_assessment(args.plan, args.results)))


def register(subs):
    p = subs.add_parser("evaluate", help="Compare expected access with observed evidence")
    p.add_argument("plan")
    p.add_argument("results")
    p.set_defaults(run=run)

