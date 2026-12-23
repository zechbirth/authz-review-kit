from reviewkit.core import assess, read_json, write_json


def compare(planned, baseline, candidate):
    before = assess(planned, baseline)
    after = assess(planned, candidate)
    prior = {r["case_id"]: r["status"] for r in before["cases"]}
    changes = []
    for current in after["cases"]:
        old = prior[current["case_id"]]
        new = current["status"]
        if old == new:
            continue
        change = "regression" if old == "pass" else "resolved" if new == "pass" else "changed"
        changes.append({"case_id": current["case_id"], "before": old, "after": new, "change": change})
    return {"changes": changes, "baseline_unplanned": before["unplanned_result_ids"],
            "candidate_unplanned": after["unplanned_result_ids"]}


def run(args):
    write_json(compare(read_json(args.plan), read_json(args.baseline), read_json(args.candidate)))


def register(subs):
    p = subs.add_parser("compare-runs", help="Compare baseline with candidate review")
    for field in ("plan", "baseline", "candidate"):
        p.add_argument(field)
    p.set_defaults(run=run)

