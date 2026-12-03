# Palimpsest v1.1.0 - Test Environment

| Item | Value |
|---|---|
| Base image | `python:${PYTHON_VERSION}-slim` (default **3.12**; supported **>= 3.8**) |
| Dependencies | none (standard library only, `unittest`) |
| Isolation | each test builds journals in a throw-away `tempfile.TemporaryDirectory` |
| Run (compose) | `docker compose run --rm test` (from this folder) |
| Run (plain) | `docker build -t pal-1.1.0 . && docker run --rm pal-1.1.0` |
| Other Python | `docker build --build-arg PYTHON_VERSION=3.9 -t pal-1.1.0-py39 .` |
| No Docker | `python -m unittest discover -s tests -t . -v` |

## Test inventory
- all v1.0.0 suites (12)
- `tests/test_upcast_migrate.py` (12): format-2 `sv`, multi-step upcast chain, raw reads, future-schema guard, duplicate-upcaster guard, **reading genuine legacy format-1 files**, append-to-format-1, migrate (backup, verify, idempotent, refuses tampered), append after migrate, CLI migrate.

## Expected result
`Ran 24 tests ... OK`

## Cross-version gate
From the project root, `scripts/upgrade_matrix.py` (or `docker compose run --rm upgrade-matrix`) must pass with this release included.
