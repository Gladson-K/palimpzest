# 05 — Threat Model

## Assets
- Journal bytes (event history), head hash, seal MAC, HMAC key, backup files.

## Adversaries
| Adversary | Capability | Detected by |
|---|---|---|
| Accidental editor | changes/deletes/reorders a line | hash chain (`verify`) |
| Malicious user without key | rewrites whole file with a valid chain | `check-seal` (head differs) |
| Malicious user without key | truncates tail | `check-seal` (`seq > total`) |
| Seal forger | edits/replaces `.seal` | HMAC check (exit 3) |
| Downgrade attacker | feeds format-2 file to v1.0.0 | format guard (exit 2, no traceback) |
| Concurrent appender | stale head fork | writer lock + head refresh (v1.4) |
| Crash during write | torn last line | `repair` (v1.4) |

## Guarantees (v1.4)
- Any modification to a record body is detected with overwhelming probability (SHA-256).
- Deletion, insertion, and reordering are detected by `seq`/`prev` checks.
- Truncation/rewrite below a seal is detected **if** a valid seal exists and the key is confidential.
- Unknown/future formats fail closed with exit 2.
- Migration never destroys the source until the target is verified, and keeps a backup.

## Non-guarantees / residual risks
- **Key compromise:** an attacker with `PALIMPSEST_KEY` can forge seals. Key custody is the user's.
- **Full-file rewrite without a seal:** a recomputed chain is internally consistent; only an
  external anchor (seal, later Merkle checkpoint) detects it.
- **Colliding canonicalization:** non-Python writers must match canonical JSON exactly; otherwise
  valid data may be rejected (fails closed, not open).
- **No encryption / access control:** the journal is readable by anyone with filesystem access.
- **No consensus:** a single writer is assumed; v2.2 multi-writer is planned, not shipped.
- **Backup hygiene:** `<path>.fmt1.bak` contains old-format data and must be protected too.

## Key handling
Keys come from `$PALIMPSEST_KEY`, never argv. Do not commit keys. v1.5 adds `kid`/`alg` and rotation.
