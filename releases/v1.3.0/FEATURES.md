# Palimpsest v1.3.0 - Features

**Theme:** Observability - query, projections, doctor  |  **Released:** 2026-12-02
**Based on:** v1.2.0

## New in this release
- **`palimpsest query PATH`** with `--type`, `--since`, `--until`, `--contains`.
- **`palimpsest stats PATH`** - record count per type, first/last timestamp.
- **Projections** - `palimpsest.query.fold(records, reducers)` rebuilds state (e.g. an account balance) from the journal.
- **`palimpsest doctor PATH`** - one JSON health report: format, record count, chain status, seal status (with `$PALIMPSEST_KEY`) and **upgrade advice** (e.g. "run `palimpsest migrate`", or "journal needs a newer release"). Exit code 3 if unhealthy.

## Journal format
- Unchanged: writes format 2, reads formats 1-2. **No migration required.**

## Upgrade notes (v1.2.0 -> v1.3.0)
Drop-in. No data changes. Use `doctor` after upgrading to confirm every journal is healthy.
