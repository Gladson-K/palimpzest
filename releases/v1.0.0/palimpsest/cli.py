import argparse
import json
import sys

from . import __version__
from .journal import Journal, JournalError, TamperError


def build_parser():
    p = argparse.ArgumentParser(prog="palimpsest")
    p.add_argument("--version", action="version", version=__version__)
    sub = p.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("append", help="append a record")
    a.add_argument("path"); a.add_argument("type"); a.add_argument("data", help="JSON payload")
    sub.add_parser("list", help="print records").add_argument("path")
    sub.add_parser("verify", help="verify hash chain").add_argument("path")
    return p


def main(argv=None):
    ns = build_parser().parse_args(argv)
    try:
        j = Journal(ns.path)
        if ns.cmd == "append":
            print(json.dumps(j.append(ns.type, json.loads(ns.data))))
        elif ns.cmd == "list":
            for r in j.records():
                print(json.dumps(r))
        elif ns.cmd == "verify":
            print("OK %d records" % j.verify())
        return 0
    except TamperError as e:
        print("TAMPERED: %s" % e, file=sys.stderr)
        return 3
    except (JournalError, ValueError) as e:
        print("error: %s" % e, file=sys.stderr)
        return 2
