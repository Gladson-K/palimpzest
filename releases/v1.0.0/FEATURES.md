# Palimpsest v1.0.0 - Features

**Theme:** Tamper-evident foundation  |  **Released:** 2026-12-02

## New in this release
- **Hash-chained append-only journal** - each record stores `prev` and `hash = SHA-256(prev + canonical-JSON(body))`.
- **Detects** edited payloads, deleted records, reordered records, sequence gaps and invalid JSON lines.
- **Durable writes** - every append is flushed and `fsync`ed.
- **Header-based format versioning** - first line `{"palimpsest": 1}`; unknown/future formats are rejected with a clear error (`FormatError`) instead of being misread.
- **CLI** - `append`, `list`, `verify`, `--version`. Exit codes: `0` ok, `2` usage/format error, `3` tampering detected.
- **Zero dependencies**, Python >= 3.8.

## Journal format
- Writes: format 1. Reads: format 1.

## Record layout (format 1)
```json
{"seq":1,"ts":1764700000.1,"type":"evt","data":{...},"prev":"000...0","hash":"ab12..."}
```

## Upgrade notes
First release - nothing to upgrade from.
