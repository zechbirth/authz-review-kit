from reviewkit.core import plan, results, read_json, write_json


def validate(kind, value):
    checked = (plan if kind == "plan" else results)(value)
    return {"kind": kind, "valid": True, "record_count": len(checked)}


def run(args):
    write_json(validate(args.kind, read_json(args.path)))


def register(subs):
    p = subs.add_parser("validate", help="Validate input JSON")
    p.add_argument("kind", choices=("plan", "results"))
    p.add_argument("path")
    p.set_defaults(run=run)

