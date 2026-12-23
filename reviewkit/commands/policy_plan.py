import itertools
from reviewkit.core import ReviewError, read_json, write_json


def generate(policy):
    if not isinstance(policy, dict):
        raise ReviewError("Policy must be an object")
    axes = []
    for field in ("principals", "resources", "actions"):
        values = policy.get(field)
        if not isinstance(values, list) or not values or any(not isinstance(v, str) or not v.strip() for v in values):
            raise ReviewError(f"Invalid {field}")
        if len(set(values)) != len(values):
            raise ReviewError(f"Duplicate {field}")
        axes.append(values)
    size = len(axes[0]) * len(axes[1]) * len(axes[2])
    if size > 10000:
        raise ReviewError("Matrix exceeds 10000 cases; split the review scope")
    combos = list(itertools.product(*axes))
    allowed = policy.get("allow", [])
    if not isinstance(allowed, list) or any(not isinstance(rule, list) or len(rule) != 3 or any(not isinstance(v, str) for v in rule) for rule in allowed):
        raise ReviewError("allow must contain [principal, resource, action] triples")
    permitted = {tuple(rule) for rule in allowed}
    if not permitted.issubset(set(combos)):
        raise ReviewError("Allow rule references unknown axis value")
    return [{"case_id": f"CASE-{i:05}", "principal": p, "resource": r, "action": a,
             "expected": "allow" if (p, r, a) in permitted else "deny"}
            for i, (p, r, a) in enumerate(combos, 1)]


def run(args):
    write_json(generate(read_json(args.policy)))


def register(subs):
    p = subs.add_parser("policy-plan", help="Generate expected cases from a permission matrix")
    p.add_argument("policy")
    p.set_defaults(run=run)

