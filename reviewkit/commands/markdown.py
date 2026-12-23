from collections import Counter
from reviewkit.core import load_assessment


def md(value):
    return str(value).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("|", "&#124;").replace("\r", " ").replace("\n", " ").replace("`", "&#96;")


def render(report):
    rows = report["cases"]
    counts = Counter(c["status"] for c in rows)
    lines = ["# Authorization review", "", f"Planned cases: {len(rows)}",
             f"Unplanned result records: {len(report['unplanned_result_ids'])}", "",
             "## Outcomes", ""]
    lines += [f"- {key}: {value}" for key, value in sorted(counts.items())]
    lines += ["", "| Case | Principal | Resource | Action | Expected | Observed | Outcome |",
              "| --- | --- | --- | --- | --- | --- | --- |"]
    keys = ("case_id", "principal", "resource", "action", "expected", "observed", "status")
    lines += ["| " + " | ".join(md(case[key]) for key in keys) + " |" for case in rows]
    return "\n".join(lines) + "\n"


def run(args):
    print(render(load_assessment(args.plan, args.results)), end="")


def register(subs):
    p = subs.add_parser("markdown", help="Render a Markdown review report")
    p.add_argument("plan")
    p.add_argument("results")
    p.set_defaults(run=run)

