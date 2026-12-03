# Palimpsest v1.0.0 - Test Environment

| Item | Value |
|---|---|
| Base image | `python:${PYTHON_VERSION}-slim` (default **3.12**; supported **>= 3.8**) |
| Dependencies | none (standard library only, `unittest`) |
| Isolation | each test builds journals in a throw-away `tempfile.TemporaryDirectory` |
| Run (compose) | `docker compose run --rm test` (from this folder) |
| Run (plain) | `docker build -t pal-1.0.0 . && docker run --rm pal-1.0.0` |
| Other Python | `docker build --build-arg PYTHON_VERSION=3.9 -t pal-1.0.0-py39 .` |
| No Docker | `python -m unittest discover -s tests -t . -v` |

## Test inventory
- `tests/test_journal.py` (12): append/verify, genesis link, reopen persistence, payload tamper, deleted record, reordered records, foreign file, future format, unicode, CLI round-trip / tamper exit code 3 / bad-JSON exit code 2.

## Expected result
`Ran 12 tests ... OK`

## Cross-version gate
From the project root, `scripts/upgrade_matrix.py` (or `docker compose run --rm upgrade-matrix`) must pass with this release included.
