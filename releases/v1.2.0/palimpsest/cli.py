import argparse
import json
import os
import sys

from . import __version__
from .journal import Journal, JournalError, TamperError
from .migrate import migrate
from .seal import check_seal, seal


def build_parser():
    p = argparse.ArgumentParser(prog="palimpsest")
    p.add_argument("--version", action="version", version=__version__)
    sub = p.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("append", help="append a record")
    a.add_argument("path"); a.add_argument("type"); a.add_argument("data", help="JSON payload")
    sub.add_parser("list", help="print records").add_argument("path")
    sub.add_parser("verify", help="verify hash chain").add_argument("path")
    sub.add_parser("seal", help="write HMAC seal (key in $PALIMPSEST_KEY)").add_argument("path")
    sub.add_parser("check-seal", help="verify journal against its seal").add_argument("path")
    sub.add_parser("migrate", help="upgrade journal file to the newest format").add_argument("path")
    return p


def main(argv=None):
    ns = build_parser().parse_args(argv)
    try:
        j = Journal(ns.path)
        if ns.cmd == "append":
            print(json.dumps(j.append(ns.type, json.loads(ns.data))))
        elif ns.cmd == "list":
            for r in j.read():
                print(json.dumps(r))
        elif ns.cmd in ("seal", "check-seal"):
            key = os.environ.get("PALIMPSEST_KEY", "").encode()
            if not key:
                raise JournalError("set PALIMPSEST_KEY")
            if ns.cmd == "seal":
                print("sealed at record %d" % seal(ns.path, key)["seq"])
            else:
                r = check_seal(ns.path, key)
                print("SEAL OK (sealed %d, +%d since)" % (r["sealed_seq"], r["appended_since"]))
        elif ns.cmd == "migrate":
            n = migrate(ns.path)
            print("migrated %d records to format 2" % n if n else "already current")
        elif ns.cmd == "verify":
            print("OK %d records" % j.verify())
        return 0
    except TamperError as e:
        print("TAMPERED: %s" % e, file=sys.stderr)
        return 3
    except (JournalError, ValueError) as e:
        print("error: %s" % e, file=sys.stderr)
        return 2
