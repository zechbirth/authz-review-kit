from reviewkit.core import plan, read_json, write_json


def select_cases(value, **criteria):
    active = {key: val for key, val in criteria.items() if val is not None}
    return [row for row in plan(value) if all(row.get(key) == val for key, val in active.items())]


def run(args):
    write_json(select_cases(read_json(args.plan), principal=args.principal,
                            resource=args.resource, action=args.action, expected=args.expected))


def register(subs):
    p = subs.add_parser("filter-plan", help="Select a subset of planned cases")
    p.add_argument("plan")
    for field in ("principal", "resource", "action"):
        p.add_argument("--" + field)
    p.add_argument("--expected", choices=("allow", "deny"))
    p.set_defaults(run=run)

