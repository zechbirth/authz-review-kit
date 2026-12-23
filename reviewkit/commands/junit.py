import xml.etree.ElementTree as ET
from reviewkit.core import load_assessment


def render(report):
    suite = ET.Element("testsuite", name="authorization-review")
    failures = errors = skipped = 0
    for row in report["cases"]:
        test = ET.SubElement(suite, "testcase", name=row["case_id"], classname="authorization")
        status = row["status"]
        if status in ("unexpected_allow", "unexpected_deny"):
            failures += 1
            ET.SubElement(test, "failure", message=status)
        elif status == "missing":
            skipped += 1
            ET.SubElement(test, "skipped", message="No completed observation")
        elif status == "error":
            errors += 1
            ET.SubElement(test, "error", message="Observation recorded as error")
    orphaned = report["unplanned_result_ids"]
    if orphaned:
        errors += 1
        test = ET.SubElement(suite, "testcase", name="unplanned-results", classname="authorization")
        ET.SubElement(test, "error", message=f"{len(orphaned)} unplanned result records")
    for key, value in {"tests":len(suite),"failures":failures,"errors":errors,"skipped":skipped}.items():
        suite.set(key, str(value))
    return ET.tostring(suite, encoding="unicode")


def run(args):
    print(render(load_assessment(args.plan, args.results)))


def register(subs):
    p = subs.add_parser("junit", help="Generate JUnit XML")
    p.add_argument("plan")
    p.add_argument("results")
    p.set_defaults(run=run)

