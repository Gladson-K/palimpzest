# Palimpsest v1.3.0 - Test Environment

| Item | Value |
|---|---|
| Base image | `python:${PYTHON_VERSION}-slim` (default **3.12**; supported **>= 3.8**) |
| Dependencies | none (standard library only, `unittest`) |
| Isolation | each test builds journals in a throw-away `tempfile.TemporaryDirectory` |
| Run (compose) | `docker compose run --rm test` (from this folder) |
| Run (plain) | `docker build -t pal-1.3.0 . && docker run --rm pal-1.3.0` |
| Other Python | `docker build --build-arg PYTHON_VERSION=3.9 -t pal-1.3.0-py39 .` |
| No Docker | `python -m unittest discover -s tests -t . -v` |

## Test inventory
- all v1.2.0 suites (32)
- `tests/test_query_doctor.py` (8): filters, fold/balance projection, stats, doctor healthy+sealed, doctor tampered, doctor unreadable future format, doctor migrate advice, CLI query/stats/doctor.

## Expected result
`Ran 40 tests ... OK`

## Cross-version gate
From the project root, `scripts/upgrade_matrix.py` (or `docker compose run --rm upgrade-matrix`) must pass with this release included.
