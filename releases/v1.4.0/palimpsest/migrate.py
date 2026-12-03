"""Journal format migration: format 1 -> 2 (adds schema version 'sv', re-chains hashes)."""
import os
import shutil

from .journal import GENESIS, Journal, body_of, canon, chain_hash
from .lock import writer_lock


def migrate(path):
    """Upgrade in place. Returns number of records rewritten (0 if already current).
    A backup `<path>.fmt1.bak` is kept. The new chain is verified before the swap."""
    with writer_lock(path):
        return _migrate(path)


def _migrate(path):
    j = Journal(path)
    if j.format >= 2:
        return 0
    j.verify()
    shutil.copy2(path, path + ".fmt1.bak")
    tmp, prev, n = path + ".tmp", GENESIS, 0
    with open(tmp, "w", encoding="utf-8") as f:
        f.write(canon({"palimpsest": 2}) + "\n")
        for rec in j.records():
            body = body_of(rec)
            body["sv"] = 1
            h = chain_hash(prev, body)
            f.write(canon(dict(body, prev=prev, hash=h)) + "\n")
            prev, n = h, n + 1
        f.flush(); os.fsync(f.fileno())
    os.replace(tmp, path)
    Journal(path).verify()
    return n
