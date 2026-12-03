# Palimpsest - Version History

| Version | Date | Theme | Writes format | Reads formats | Tests |
|---|---|---|:-:|:-:|:-:|
| v1.0.0 | 2026-12-02 | Tamper-evident foundation | 1 | 1 | 12 |
| v1.1.0 | 2026-12-02 | Schema evolution & safe format migration | 2 | 1-2 | 24 |
| v1.2.0 | 2026-12-02 | HMAC seals | 2 | 1-2 | 32 |
| v1.3.0 | 2026-12-02 | Query, projections, doctor | 2 | 1-2 | 40 |

Upgrade-matrix checks (all release pairs + migration paths): **58** at v1.3.0.

Each row has `releases/vX.Y.Z/FEATURES.md` and `releases/vX.Y.Z/TESTING.md`.

## Versioning policy
- **PATCH** (1.3.x): bug fixes only; no format, CLI or API change.
- **MINOR** (1.x.0): additive features; may introduce a *new journal format* but must keep reading all older ones and must ship a `migrate` path.
- **MAJOR** (x.0.0): may remove deprecated commands/APIs after >= 2 minor releases of deprecation warnings; must still ship a migration tool from the last release of the previous major.

## Planned (not implemented)
Ideas only, so they are not claimed as features: Merkle checkpoints for O(log n) partial verification, journal compaction with sealed snapshots, pluggable hash algorithms (format 3), signed multi-writer seals.
