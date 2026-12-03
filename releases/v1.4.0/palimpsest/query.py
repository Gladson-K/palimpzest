"""Read-side helpers: filtering, projections (fold) and statistics."""
from .journal import canon


def select(records, type=None, since=None, until=None, contains=None):
    for r in records:
        if type is not None and r["type"] != type:
            continue
        if since is not None and r["ts"] < since:
            continue
        if until is not None and r["ts"] > until:
            continue
        if contains is not None and contains not in str(r["data"]) and contains not in canon(r["data"]):
            continue
        yield r


def fold(records, reducers, initial=None):
    """Rebuild state: reducers maps type -> fn(state, data) -> state."""
    state = {} if initial is None else initial
    for r in records:
        fn = reducers.get(r["type"])
        if fn:
            state = fn(state, r["data"])
    return state


def stats(records):
    out = {"records": 0, "types": {}, "first_ts": None, "last_ts": None}
    for r in records:
        out["records"] += 1
        out["types"][r["type"]] = out["types"].get(r["type"], 0) + 1
        out["first_ts"] = r["ts"] if out["first_ts"] is None else out["first_ts"]
        out["last_ts"] = r["ts"]
    return out
