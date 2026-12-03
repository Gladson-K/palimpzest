# Palimpsest v1.2.0 - Test Environment

| Item | Value |
|---|---|
| Base image | `python:${PYTHON_VERSION}-slim` (default **3.12**; supported **>= 3.8**) |
| Dependencies | none (standard library only, `unittest`) |
| Isolation | each test builds journals in a throw-away `tempfile.TemporaryDirectory` |
| Run (compose) | `docker compose run --rm test` (from this folder) |
| Run (plain) | `docker build -t pal-1.2.0 . && docker run --rm pal-1.2.0` |
| Other Python | `docker build --build-arg PYTHON_VERSION=3.9 -t pal-1.2.0-py39 .` |
| No Docker | `python -m unittest discover -s tests -t . -v` |

## Test inventory
- all v1.1.0 suites (24)
- `tests/test_seal.py` (8): seal + growth, truncation, full rewrite, wrong key, forged seal, missing seal, empty journal, CLI exit codes (incl. missing key).

## Expected result
`Ran 32 tests ... OK`

## Cross-version gate
From the project root, `scripts/upgrade_matrix.py` (or `docker compose run --rm upgrade-matrix`) must pass with this release included.
