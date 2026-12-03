import argparse
import json
import os
import sys

from . import __version__
from .doctor import diagnose
from .journal import Journal, JournalError, SUPPORTED_FORMATS, TamperError, create
from .migrate import migrate
from .query import select, stats
from .repair import repair
from .seal import check_seal, seal


def _json_flag(sp):
    sp.add_argument("--json", action="store_true", default=argparse.SUPPRESS,
                    help="machine-readable output")


def build_parser():
    p = argparse.ArgumentParser(prog="palimpsest")
    p.add_argument("--version", action="version", version=__version__)
    p.add_argument("--json", action="store_true", help="machine-readable output")
    sub = p.add_subparsers(dest="cmd", required=True)
    i = sub.add_parser("init", help="create a new journal")
    i.add_argument("path"); i.add_argument("--format", type=int, choices=SUPPORTED_FORMATS); _json_flag(i)
    a = sub.add_parser("append", help="append a record")
    a.add_argument("path"); a.add_argument("type"); a.add_argument("data", help="JSON payload"); _json_flag(a)
    lst = sub.add_parser("list", help="print records")
    lst.add_argument("path"); _json_flag(lst)
    t = sub.add_parser("tail", help="print the last N records")
    t.add_argument("path"); t.add_argument("-n", type=int, default=10); _json_flag(t)
    v = sub.add_parser("verify", help="verify hash chain")
    v.add_argument("path"); _json_flag(v)
    q = sub.add_parser("query", help="filter records (upcast-free raw view)")
    q.add_argument("path"); q.add_argument("--type"); q.add_argument("--since", type=float)
    q.add_argument("--until", type=float); q.add_argument("--contains"); _json_flag(q)
    s = sub.add_parser("stats", help="record counts by type")
    s.add_argument("path"); _json_flag(s)
    d = sub.add_parser("doctor", help="health + upgrade advice")
    d.add_argument("path"); _json_flag(d)
    sl = sub.add_parser("seal", help="write HMAC seal (key in $PALIMPSEST_KEY)")
    sl.add_argument("path"); _json_flag(sl)
    cs = sub.add_parser("check-seal", help="verify journal against its seal")
    cs.add_argument("path"); _json_flag(cs)
    m = sub.add_parser("migrate", help="upgrade journal file to the newest format")
    m.add_argument("path"); _json_flag(m)
    r = sub.add_parser("repair", help="truncate a torn trailing line after a crash")
    r.add_argument("path"); _json_flag(r)
    return p


def emit(value, pretty=False):
    print(json.dumps(value, indent=2 if pretty else None))


def main(argv=None):
    ns = build_parser().parse_args(argv)
    try:
        if ns.cmd == "init":
            j = create(ns.path, ns.format)
            emit({"path": ns.path, "format": j.format})
            return 0
        if ns.cmd == "repair":
            removed = repair(ns.path)
            emit({"repaired": removed}) if ns.json else print(
                "repaired %d record(s)" % removed if removed else "nothing to repair")
            return 0
        j = Journal(ns.path)
        if ns.cmd == "append":
            print(json.dumps(j.append(ns.type, json.loads(ns.data))))
        elif ns.cmd in ("list", "query", "tail"):
            rows = list(j.read())
            if ns.cmd == "query":
                rows = list(select(rows, ns.type, ns.since, ns.until, ns.contains))
            elif ns.cmd == "tail":
                rows = rows[-ns.n:] if ns.n > 0 else []
            if ns.json:
                emit(rows)
            else:
                for r in rows:
                    print(json.dumps(r))
        elif ns.cmd == "stats":
            emit(stats(j.read()), pretty=not ns.json)
        elif ns.cmd == "doctor":
            rep = diagnose(ns.path, os.environ.get("PALIMPSEST_KEY", "").encode() or None)
            emit(rep, pretty=not ns.json)
            return 0 if rep["status"] == "healthy" else 3
        elif ns.cmd in ("seal", "check-seal"):
            key = os.environ.get("PALIMPSEST_KEY", "").encode()
            if not key:
                raise JournalError("set PALIMPSEST_KEY")
            if ns.cmd == "seal":
                doc = seal(ns.path, key)
                emit({"sealed_seq": doc["seq"]}) if ns.json else print(
                    "sealed at record %d" % doc["seq"])
            else:
                r = check_seal(ns.path, key)
                emit(r) if ns.json else print(
                    "SEAL OK (sealed %d, +%d since)" % (r["sealed_seq"], r["appended_since"]))
        elif ns.cmd == "migrate":
            n = migrate(ns.path)
            emit({"migrated": n, "format": 2}) if ns.json else print(
                "migrated %d records to format 2" % n if n else "already current")
        elif ns.cmd == "verify":
            n = j.verify()
            emit({"ok": True, "records": n}) if ns.json else print("OK %d records" % n)
        return 0
    except TamperError as e:
        print("TAMPERED: %s" % e, file=sys.stderr)
        return 3
    except (JournalError, ValueError) as e:
        print("error: %s" % e, file=sys.stderr)
        return 2
