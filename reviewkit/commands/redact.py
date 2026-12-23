import re
from reviewkit.core import read_json, write_json

SENSITIVE = frozenset(("password", "passwd", "secret", "clientsecret", "token",
                       "accesstoken", "refreshtoken", "authorization", "apikey",
                       "cookie", "setcookie", "privatekey"))


def redact(value):
    """Redact named fields only. Review free-form strings separately."""
    if isinstance(value, dict):
        return {key: "[REDACTED]" if re.sub(r"[^a-z0-9]", "", key.lower()) in SENSITIVE
                else redact(item) for key, item in value.items()}
    if isinstance(value, list):
        return [redact(item) for item in value]
    return value


def run(args):
    write_json(redact(read_json(args.json)))


def register(subs):
    p = subs.add_parser("redact", help="Redact common sensitive JSON field names; inspect free text separately")
    p.add_argument("json")
    p.set_defaults(run=run)

