# 03 — System Architecture

## Current (shipped v1.3.0)
```
              CLI (cli.py)
   ┌────┬──────┬───────┬──────┬───────┬─────────┬─────────┐
   │init?│append│verify │list  │query  │seal     │migrate  │
   └────┴──┬───┴───┬───┴───┬──┴───┬───┴────┬────┴────┬────┘
          │       │       │      │        │         │
      journal.py  │   registry.py  query.py  seal.py  migrate.py  doctor.py
          │       │       │      │        │         │
          └───────┴───────┴──────┴────────┴─────────┘
                    Journal file (JSON lines)
```

### Journal invariants
- Line 1: `{"palimpsest": <format>}`; formats 1–2 supported in v1.x.
- Record: `{seq, ts, type, data[, sv], prev, hash}`; `hash = SHA256(prev + canon(body))`.
- `prev` of record 1 is 64 zeroes; `seq` increments by 1; `verify` re-computes every link.
- Format ≥ 2 adds `sv` to the hashed body; format-1 files stay format 1 until migrated.
- `migrate` verifies, copies to `<path>.fmt1.bak`, writes `<path>.tmp`, fsyncs, `os.replace`s, re-verifies.
- `seal` writes `<path>.seal` with `{seq, head, mac}`, `mac = HMAC-SHA256(key, "seq:head")`.

## Target (v1.4 → v2.x)
```
 CLI ──► WriterLock ──► Journal (head cache + repair)
              │             │
              │             ├─ tail index (.idx)         [v1.5]
              │             ├─ seal (.seal, kid/alg)     [v1.4/1.5]
              │             └─ Merkle checkpoint records [v2.0]
              │
   read path ─┴─► registry (upcast) ─► query/fold ─► JSON / HTTP [v2.1]
```

- **WriterLock:** advisory lock file beside the journal; append/seal/migrate/repair hold it and
  refresh the head underneath it, eliminating stale-head forks.
- **Tail index:** rebuildable sidecar caching `head`/`seq`; never authoritative — verify still scans.
- **Repair:** truncate only a torn last line after proving all earlier records valid.
- **Merkle checkpoints:** planned format 3, inclusion proofs and partial verification.
- **HTTP API:** planned read-only, loopback by default; writes remain local CLI-only.

## Data flow (append)
`CLI → parse JSON → lock → refresh head → build body → hash → append line → fsync → unlock`.

## Failure model
Crash before fsync: line may be absent or partial; `repair` truncates the last line only.
Crash during `os.replace`: either old or new file is present; both verify.
Wrong/missing key: exit 2 for missing key, exit 3 for seal failure.
