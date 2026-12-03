# Palimpsest v1.4.0 - Features

**Theme:** Quick product - install, writer lock, crash recovery  |  **Released:** 2026-12-03
**Based on:** v1.3.0

## New in this release
- **Installable package** - `pip install ./releases/v1.4.0` provides the `palimpsest` console script.
- **`palimpsest init PATH`** - explicit journal creation, optional `--format` (1 or 2); refuses to overwrite.
- **`palimpsest tail PATH -n N`** - print the last N normalised records.
- **`palimpsest repair PATH`** - drop a torn trailing line left by a crash, keeping `<path>.bad.bak`; refuses mid-file tampering.
- **Writer lock** - `append`, `seal`, `migrate` and `repair` take an advisory lock and refresh the head underneath it, so concurrent writers cannot fork the chain.
- **`--json`** - stable machine-readable output for `init`, `list`, `query`, `tail`, `verify`, `stats`, `doctor`, `seal`, `check-seal`, `migrate` and `repair`.
- **`query --contains`** also matches canonical JSON (`"amt":5`) as well as the legacy Python-style rendering.
- **Docs & governance** - research analysis, product spec, architecture, format spec, threat model, quickstart, version plans, LICENSE, AI-USE, SECURITY and CI template.

## Inherited (unchanged)
Hash-chain verification, schema upcasters, format 1→2 migration, HMAC seals, query/fold/stats, doctor.

## Journal format
- Unchanged: writes format 2, reads formats 1-2. **No migration required.**

## Upgrade notes (v1.3.0 -> v1.4.0)
Drop-in. No data changes; no re-seal required. Run `palimpsest doctor PATH` after upgrading.
