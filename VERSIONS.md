# Palimpsest - Version History

| Version | Date | Theme | Writes format | Reads formats | Tests |
|---|---|---|---|:-:|:-:|
| v1.0.0 | 2026-12-02 | Tamper-evident foundation | 1 | 1 | 12 |
| v1.1.0 | 2026-12-02 | Schema evolution & safe format migration | 2 | 1-2 | 24 |
| v1.2.0 | 2026-12-02 | HMAC seals | 2 | 1-2 | 32 |
| v1.3.0 | 2026-12-02 | Query, projections, doctor | 2 | 1-2 | 40 |
| v1.4.0 | 2026-12-03 | Quick product: install, writer lock, repair | 2 | 1-2 | 52 |

Upgrade-matrix checks (all release pairs + migration paths): **92** at v1.4.0.

Each row has `releases/vX.Y.Z/FEATURES.md` and `releases/vX.Y.Z/TESTING.md`.

Git branches: `main <- develop <- dev/version1.0 … dev/version1.4`; see `docs/08-release-and-branching.md`.

## Versioning policy
- **PATCH** (1.4.x): bug fixes only; no format, CLI or API change.
- **MINOR** (1.x.0): additive features; may introduce a *new journal format* but must keep reading all older ones and must ship a `migrate` path.
- **MAJOR** (x.0.0): may remove deprecated commands/APIs after >= 2 minor releases of deprecation warnings; must still ship a migration tool from the last release of the previous major.

## Planned (not implemented)
Ideas only, so they are not claimed as features: tail index/checkpoint (v1.5), Merkle checkpoints for O(log n) partial verification (v2.0), compaction with sealed snapshots, read-only HTTP API and non-Python verifiers (v2.1), multi-writer with fencing and pluggable hash (v2.2), federated anchoring (v3.0).
