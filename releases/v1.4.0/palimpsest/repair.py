"""Repair a torn trailing line left by a crash during append."""
import json
import os
import shutil

from .journal import GENESIS, Journal, SUPPORTED_FORMATS, FormatError, TamperError, body_of, chain_hash
from .lock import writer_lock


def _check_header(path):
    with open(path, encoding="utf-8") as f:
        try:
            fmt = json.loads(f.readline())["palimpsest"]
        except (ValueError, KeyError, TypeError):
            raise FormatError("not a palimpsest journal")
    if fmt not in SUPPORTED_FORMATS:
        raise FormatError("journal format %r is not supported by this version" % fmt)


def _torn(line):
    try:
        json.loads(line)
    except ValueError:
        return True
    return False


def _repair(path):
    _check_header(path)
    with open(path, encoding="utf-8") as f:
        lines = f.readlines()
    prev, n = GENESIS, 0
    for i, line in enumerate(lines[1:], 2):
        if not line.strip():
            continue
        if i == len(lines) and _torn(line):
            shutil.copy2(path, path + ".bad.bak")
            tmp = path + ".repair.tmp"
            with open(tmp, "w", encoding="utf-8") as out:
                out.writelines(lines[:i - 1])
                out.flush()
                os.fsync(out.fileno())
            os.replace(tmp, path)
            Journal(path).verify()
            return 1
        try:
            rec = json.loads(line)
        except ValueError:
            raise TamperError("line %d is not valid JSON" % i)
        if (rec.get("seq") != n + 1 or rec.get("prev") != prev
                or chain_hash(prev, body_of(rec)) != rec.get("hash")):
            raise TamperError("hash mismatch at record %d" % (i - 1))
        prev, n = rec["hash"], rec["seq"]
    return 0


def repair(path):
    """Drop a torn last line after proving the preceding chain is intact.
    Returns the number of records removed. A backup is kept at `<path>.bad.bak`."""
    with writer_lock(path):
        return _repair(path)
