import csv
import sys
from reviewkit.core import PLAN_FIELDS, plan, read_json


def safe_cell(value):
    return "'" + value if value.lstrip().startswith(("=", "+", "-", "@")) or value.startswith(("\t", "\r")) else value


def export_rows(value, stream):
    writer = csv.DictWriter(stream, fieldnames=(*PLAN_FIELDS, "observed"), lineterminator="\n")
    writer.writeheader()
    for row in plan(value):
        writer.writerow({**{k: safe_cell(v) for k, v in row.items()}, "observed": ""})


def run(args):
    export_rows(read_json(args.plan), sys.stdout)


def register(subs):
    p = subs.add_parser("export-csv", help="Export planned cases to CSV")
    p.add_argument("plan")
    p.set_defaults(run=run)

