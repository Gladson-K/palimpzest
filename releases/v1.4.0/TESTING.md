# Palimpsest v1.4.0 - Test Environment

| Item | Value |
|---|---|
| Base image | `python:${PYTHON_VERSION}-slim` (default **3.12**; supported **>= 3.8**) |
| Dependencies | none (standard library only, `unittest`) |
| Isolation | each test builds journals in a throw-away `tempfile.TemporaryDirectory` |
| Run (compose) | `docker compose run --rm test-v1_4_0` |
| Run (plain) | `docker build -t pal-1.4.0 . && docker run --rm pal-1.4.0` |
| Other Python | `docker build --build-arg PYTHON_VERSION=3.9 -t pal-1.4.0-py39 .` |
| No Docker | `python -m unittest discover -s tests -t . -v` |

## Test inventory
- all v1.3.0 suites (40)
- `tests/test_init_tail_repair.py` (9): create format 1/2, refuse overwrite, tail -n, torn-tail repair with backup, no-op repair, mid-file tamper refusal, CLI JSON verify, CLI init/tail/repair.
- `tests/test_lock.py` (2): four concurrent processes append 100 records into one verified chain; stale handle refreshes head.
- `tests/test_query_doctor.py` +1: canonical-JSON `--contains` match.

## Expected result
`Ran 52 tests ... OK`

## Cross-version gate
From the project root, `scripts/upgrade_matrix.py` (or `docker compose run --rm upgrade-matrix`) must pass with this release included (92 checks at v1.4.0).
