# 06 — Testing & Validation

## Levels
| Level | What | Where |
|---|---|---|
| L0 unit | journal, chain, format guard, upcasters, migration, seal, query, doctor | `releases/vX.Y.Z/tests/` |
| L1 CLI | exit codes (0/2/3), JSON output, new v1.4 commands | same suites |
| L2 cross-version | every writer × every reader, forward-format rejection, migration paths | `scripts/upgrade_matrix.py` |
| L3 container | each release's Docker image runs its suite; matrix image runs L2 | `scripts/test_all.sh` |

## Commands
```bash
cd releases/v1.4.0 && python -m unittest discover -s tests -t . -v
python scripts/upgrade_matrix.py
docker compose run --rm test-v1_4_0
docker compose run --rm upgrade-matrix
PY_VERSIONS="3.8 3.12 3.13" scripts/test_all.sh
```

## Expected counts
| Release | Unit tests | Notes |
|---|---|---|
| v1.0.0 | 12 | foundation |
| v1.1.0 | 24 | + upcast/migrate |
| v1.2.0 | 32 | + seal |
| v1.3.0 | 40 | + query/doctor |
| v1.4.0 | 40 + new | + init/tail/repair/lock |
| matrix | 58 at v1.3.0 | grows with release count |

## Acceptance rules
- Inherited suites must remain green in every new release.
- Any format change requires a hand-built legacy fixture test.
- Reader must reject a newer format cleanly: exit 2, no traceback.
- Migration must refuse tampered input and leave no backup behind on failure.
- Docker runs use `python:${PYTHON_VERSION}-slim`, default 3.12, supported >= 3.8.
