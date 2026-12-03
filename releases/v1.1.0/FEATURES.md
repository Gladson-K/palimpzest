# Palimpsest v1.1.0 - Features

**Theme:** Schema evolution & safe format migration  |  **Released:** 2026-12-02
**Based on:** v1.0.0

## New in this release
- **Per-record schema version (`sv`)** - payload shape can change over time without rewriting history.
- **Upcaster registry** (`palimpsest.registry`) - register pure functions `fn(data) -> data` that lift `type` payloads from schema *N* to *N+1*; chains run automatically (`journal.read(registry)`).
- **Journal format 2** - new journals include `sv` in the hashed body. v1.1.0 still **reads and appends to format-1 journals** (they stay format 1 until migrated).
- **`palimpsest migrate PATH`** - verifies the chain, keeps a `PATH.fmt1.bak` backup, re-chains to format 2 atomically (`os.replace`), re-verifies. Idempotent; refuses tampered input.
- `list` now prints normalised records (`seq, ts, type, sv, data`).
- Future-schema guard: reading a record whose `sv` is newer than the registry knows raises `UpcastError`.

## Journal format
- Writes: format 2 (new files). Reads: formats 1-2.

## Upgrade notes (v1.0.0 -> v1.1.0)
- Existing format-1 journals keep working unchanged. Run `palimpsest migrate` when convenient.
- **Downgrade warning:** v1.0.0 cannot read format-2 journals (it fails cleanly with exit code 2). Keep `*.fmt1.bak` until all consumers are upgraded.
