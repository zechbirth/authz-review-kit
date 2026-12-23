import csv
from reviewkit.core import ReviewError, results, write_json


def import_rows(stream):
    reader = csv.DictReader(stream)
    header = reader.fieldnames or []
    if not {"case_id", "observed"}.issubset(header) or len(set(header)) != len(header):
        raise ReviewError("CSV requires unique headers including case_id and observed")
    return results([{"case_id": row.get("case_id"), "observed": row.get("observed")} for row in reader])


def run(args):
    with open(args.csv, newline="", encoding="utf-8-sig") as stream:
        write_json(import_rows(stream))


def register(subs):
    p = subs.add_parser("import-csv", help="Convert recorded decisions from CSV to JSON")
    p.add_argument("csv")
    p.set_defaults(run=run)

