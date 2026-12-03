# 07 — Version Roadmap

Branch notation: `main <- develop <- dev/versionX.Y`.

| Branch | Version | Theme | Writes/Reads | Exit criteria |
|---|---|---|---|---|
| `dev/version1.0` | v1.0.0 | Tamper-evident foundation | 1 / 1 | 12 tests, shipped |
| `dev/version1.1` | v1.1.0 | Schema evolution + migration | 2 / 1–2 | 24 tests, shipped |
| `dev/version1.2` | v1.2.0 | HMAC seals | 2 / 1–2 | 32 tests, shipped |
| `dev/version1.3` | v1.3.0 | Query, projections, doctor | 2 / 1–2 | 40 tests, 58 matrix, shipped |
| `dev/version1.4` | v1.4.0 | Quick product: install, lock, repair | 2 / 1–2 | package, 5-min quickstart, concurrent appends, matrix |
| `dev/version1.5` | v1.5.0 | Operability: index, rotation, key ids | 2 / 1–2 | 1M-record perf, rotation/index tests |
| `dev/version2.0` | v2.0.0 | Merkle proofs, format 3, signed seals | 3 / 1–3 | independent proof verifier, migration 2→3 |
| `dev/version2.1` | v2.1.0 | Read-only HTTP API, JSONL, non-Python verifiers | 3 / 1–3 | 2 external verifiers pass matrix |
| `dev/version2.2` | v2.2.0 | Multi-writer, pluggable hash | 4 / 1–4 | 3-writer demo without forks |
| `dev/version3.0` | v3.0.0 | Federated anchoring (stretch) | TBD | external security review |

Detailed plans: [v1.4](versions/v1.4.md), [v1.5](versions/v1.5.md), [v2.0](versions/v2.0.md),
[v2.1](versions/v2.1.md), [v2.2](versions/v2.2.md), [v3.0](versions/v3.0.md).
Retrospectives: [v1.0](../v1.0.md), [v1.1](../v1.1.md), [v1.2](../v1.2.md), [v1.3](../v1.3.md).

## Versioning policy
- PATCH: bug fixes only; no format/CLI/API change.
- MINOR: additive; may add a format but must read all older formats and ship `migrate`.
- MAJOR: may remove deprecated APIs after two minor releases of warnings; must migrate from prior major.
