# Palimpsest - Upgrade Support Guide

## 1. Quick check
```bash
palimpsest --version
palimpsest doctor journal.pal      # v1.3.0+: tells you if a migration is advised
palimpsest verify journal.pal      # all versions
```

## 2. Upgrade paths
| From -> To | Data change? | Steps |
|---|---|---|
| any -> same MAJOR.MINOR, newer PATCH | No | install new release |
| v1.0.0 -> v1.1.0 | Optional | install; keep working on format 1, or run `palimpsest migrate j.pal` |
| v1.1.0 -> v1.2.0 | No | install; optionally `seal` |
| v1.2.0 -> v1.3.0 | No | install; run `doctor` |
| v1.3.0 -> v1.4.0 | No | install; run `doctor`; use `init`/`tail`/`repair` when needed |
| v1.0.0 -> v1.4.0 | Optional | install; `migrate`; optional `seal` |

Skipping versions is supported: every release reads every earlier format (checked by `scripts/upgrade_matrix.py`).

## 3. Migrating a journal (format 1 -> 2)
```bash
cp j.pal j.pal.manual-backup      # belt and braces (migrate also writes j.pal.fmt1.bak)
palimpsest verify  j.pal          # must be OK first - migrate refuses tampered input
palimpsest migrate j.pal          # "migrated N records to format 2"
palimpsest verify  j.pal
```
Migration **changes record hashes** (the hashed body gains `sv`). Therefore:
- re-create any `.seal` after migrating (`palimpsest seal j.pal`);
- external systems that stored old head hashes must store the new head (`palimpsest doctor`, or `Journal(path).head`).

## 4. Rollback / downgrade
- Format-1 journals: restore `j.pal.fmt1.bak` (or your manual backup).
- A release that does not know a format exits with code 2 and `journal format N is not supported by this version` - it never guesses. Upgrade the tool or restore a backup.
- Downgrading the tool *without* migrating back is only safe if no journal was migrated.

## 4a. Crash recovery (v1.4.0+)
A crash during an append can leave an incomplete last line. `verify` and `doctor` report it as
tampering; `repair` removes only that torn line after proving the earlier chain is intact and
keeps `<path>.pal.bad.bak`:
```bash
palimpsest verify journal.pal      # TAMPERED: line N is not valid JSON
palimpsest repair journal.pal      # repaired 1 record(s)
palimpsest verify journal.pal
```
`repair` refuses to touch a valid-looking but altered record in the middle of a journal — restore
from backup and investigate instead. Concurrent appenders are safe from v1.4.0 onwards.

## 5. Schema (payload) evolution - the recommended workflow
1. Never edit old records. Change the payload shape in new code.
2. Register an upcaster for the old shape:
   ```python
   reg = UpcasterRegistry()
   @reg.register("user", 1)            # v1 -> v2
   def _(d): return {"first": d["name"], "last": ""}
   j.append("user", {...new shape...}, registry=reg)   # stamped sv=2
   for rec in j.read(reg): ...         # every record arrives in the newest shape
   ```
3. Add a test with a hand-built old-shape record (see `tests/test_upcast_migrate.py`).

## 6. Exit codes
`0` OK | `2` usage error, unsupported/foreign format, missing key | `3` tampering or seal failure.

## 7. Troubleshooting
| Symptom | Cause | Fix |
|---|---|---|
| `journal format 2 is not supported by this version` | old tool, new journal | upgrade tool (or restore `.fmt1.bak`) |
| `TAMPERED: hash mismatch at record N` | file edited / corrupted | restore backup; investigate record N |
| `TAMPERED: journal truncated below sealed record` | tail lost | restore from backup, compare with seal |
| `seal MAC invalid` | wrong `PALIMPSEST_KEY` or edited seal | use correct key; re-seal only after verifying chain |
| `check-seal` fails right after `migrate` | hashes changed | re-run `palimpsest seal` |
| `line N is not valid JSON` after a crash | torn trailing append | `palimpsest repair` (keeps `.bad.bak`) |
