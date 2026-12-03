# Palimpsest - Feature Matrix

Palimpsest is a tamper-evident, append-only event journal with schema evolution built in. Per-release detail: `releases/vX.Y.Z/FEATURES.md`.

| Feature | v1.0.0 | v1.1.0 | v1.2.0 | v1.3.0 | v1.4.0 |
|---|---|---|---|---|---|
| SHA-256 hash-chained append-only journal | yes | yes | yes | yes | yes |
| Tamper / delete / reorder detection | yes | yes | yes | yes | yes |
| fsync-durable appends | yes | yes | yes | yes | yes |
| Format header + future-format rejection | yes | yes | yes | yes | yes |
| CLI: append / list / verify | yes | yes | yes | yes | yes |
| Per-record schema version (`sv`) | - | yes | yes | yes | yes |
| Upcaster registry (schema evolution) | - | yes | yes | yes | yes |
| `migrate` format 1 -> 2 (backup, atomic) | - | yes | yes | yes | yes |
| Reads legacy format-1 journals | n/a | yes | yes | yes | yes |
| HMAC seals (truncation / rewrite detection) | - | - | yes | yes | yes |
| `query`, `stats`, projections (`fold`) | - | - | - | yes | yes |
| `doctor` health report + upgrade advice | - | - | - | yes | yes |
| Installable wheel + `palimpsest` console script | - | - | - | - | yes |
| `init`, `tail`, `repair` commands | - | - | - | - | yes |
| Writer lock (safe concurrent appenders) | - | - | - | - | yes |
| `--json` machine output | - | - | - | - | yes |

## Design principles (hold for every release)
1. **Standard library only** - nothing to break between releases.
2. **Never misread data** - unknown formats fail loudly with exit code 2.
3. **Newer reads older** - every release reads all earlier formats.
4. **Migrations are explicit, atomic and reversible** (backup + verify before swap).
5. **Every release ships its own Docker test environment** and joins the cross-version matrix.
