"""Palimpsest - hash-chained, append-only journal (formats 1-2)."""
import hashlib
import json
import os
import time

from .lock import writer_lock

SUPPORTED_FORMATS = (1, 2)
GENESIS = "0" * 64


class JournalError(Exception):
    pass


class TamperError(JournalError):
    pass


class FormatError(JournalError):
    pass


def canon(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def chain_hash(prev, body):
    return hashlib.sha256((prev + canon(body)).encode("utf-8")).hexdigest()


def body_of(rec):
    return {k: v for k, v in rec.items() if k not in ("prev", "hash")}


def create(path, fmt=None):
    """Create a new journal. Refuses to overwrite a non-empty existing file."""
    fmt = Journal.FORMAT if fmt is None else int(fmt)
    if fmt not in SUPPORTED_FORMATS:
        raise FormatError("unsupported journal format %r" % fmt)
    if os.path.exists(path) and os.path.getsize(path) > 0:
        Journal(path)
        raise JournalError("journal already exists: %s" % path)
    with open(path, "w", encoding="utf-8") as f:
        f.write(canon({"palimpsest": fmt}) + "\n")
        f.flush()
        os.fsync(f.fileno())
    return Journal(path)


class Journal:
    FORMAT = 2  # format written to NEW journals (format 2 adds per-record schema version 'sv')

    def __init__(self, path):
        self.path = path
        if not os.path.exists(path) or os.path.getsize(path) == 0:
            with open(path, "w", encoding="utf-8") as f:
                f.write(canon({"palimpsest": self.FORMAT}) + "\n")
        self.format = self._read_format()
        self._refresh()

    def _refresh(self):
        self._head, self._seq = GENESIS, 0
        for rec in self.records():
            self._head, self._seq = rec["hash"], rec["seq"]

    @property
    def head(self):
        return self._head

    @property
    def seq(self):
        return self._seq

    def _read_format(self):
        with open(self.path, encoding="utf-8") as f:
            try:
                fmt = json.loads(f.readline())["palimpsest"]
            except (ValueError, KeyError, TypeError):
                raise FormatError("not a palimpsest journal")
        if fmt not in SUPPORTED_FORMATS:
            raise FormatError(
                "journal format %r is not supported by this version (supported: %s)"
                % (fmt, ", ".join(map(str, SUPPORTED_FORMATS))))
        return fmt

    def records(self):
        with open(self.path, encoding="utf-8") as f:
            f.readline()
            for n, line in enumerate(f, 2):
                if line.strip():
                    try:
                        yield json.loads(line)
                    except ValueError:
                        raise TamperError("line %d is not valid JSON" % n)

    def append(self, type, data, ts=None, sv=None, registry=None):
        with writer_lock(self.path):
            self._refresh()
            body = {"seq": self._seq + 1,
                    "ts": ts if ts is not None else round(time.time(), 6),
                    "type": type, "data": data}
            if self.format >= 2:  # format-1 journals stay format 1 until `migrate`
                if sv is None:
                    sv = registry.latest(type) if registry else 1
                body["sv"] = sv
            rec = dict(body, prev=self._head, hash=chain_hash(self._head, body))
            with open(self.path, "a", encoding="utf-8") as f:
                f.write(canon(rec) + "\n")
                f.flush()
                os.fsync(f.fileno())
            self._head, self._seq = rec["hash"], rec["seq"]
        return rec

    def read(self, registry=None):
        """Yield records normalised to {seq, ts, type, sv, data}; upcast if a registry is given."""
        for rec in self.records():
            sv, data = rec.get("sv", 1), rec["data"]
            if registry is not None:
                sv, data = registry.upcast(rec["type"], sv, data)
            yield {"seq": rec["seq"], "ts": rec["ts"], "type": rec["type"], "sv": sv, "data": data}

    def verify(self):
        prev, n = GENESIS, 0
        for rec in self.records():
            n += 1
            if rec.get("seq") != n:
                raise TamperError("sequence gap at record %d" % n)
            if rec.get("prev") != prev:
                raise TamperError("broken link at record %d" % n)
            if chain_hash(prev, body_of(rec)) != rec.get("hash"):
                raise TamperError("hash mismatch at record %d" % n)
            prev = rec["hash"]
        return n
