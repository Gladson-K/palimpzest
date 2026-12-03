"""HMAC seals: pin the journal head so truncation / rollback / full rewrites are detectable."""
import hashlib
import hmac
import json
import os

from .journal import Journal, JournalError, TamperError
from .lock import writer_lock


def seal_path(path):
    return path + ".seal"


def _mac(key, seq, head):
    return hmac.new(key, ("%d:%s" % (seq, head)).encode("utf-8"), hashlib.sha256).hexdigest()


def seal(path, key):
    with writer_lock(path):
        return _seal(path, key)


def _seal(path, key):
    j = Journal(path)
    j.verify()
    doc = {"seq": j.seq, "head": j.head}
    doc["mac"] = _mac(key, doc["seq"], doc["head"])
    tmp = seal_path(path) + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(doc, f)
    os.replace(tmp, seal_path(path))
    return doc


def check_seal(path, key):
    j = Journal(path)
    total = j.verify()
    if not os.path.exists(seal_path(path)):
        raise JournalError("no seal file for %s" % path)
    with open(seal_path(path), encoding="utf-8") as f:
        doc = json.load(f)
    if not hmac.compare_digest(doc.get("mac", ""), _mac(key, doc["seq"], doc["head"])):
        raise TamperError("seal MAC invalid (wrong key or forged seal)")
    if doc["seq"] > total:
        raise TamperError("journal truncated below sealed record %d" % doc["seq"])
    if doc["seq"] > 0:
        for rec in j.records():
            if rec["seq"] == doc["seq"]:
                if rec["hash"] != doc["head"]:
                    raise TamperError("journal diverges from seal at record %d" % doc["seq"])
                break
    return {"sealed_seq": doc["seq"], "appended_since": total - doc["seq"]}
