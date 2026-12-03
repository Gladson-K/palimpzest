# Palimpsest

A tamper-evident, append-only event journal with **built-in schema evolution and format migration** - designed so that old data stays readable across many releases.
(A *palimpsest* is a manuscript written over earlier writing; here, history is never erased, only layered and verifiable.)

## Layout
```
releases/vX.Y.Z/        complete, self-contained release: palimpsest/ tests/ Dockerfile docker-compose.yml FEATURES.md TESTING.md
scripts/                test_all.sh  upgrade_matrix.py  new_release.sh  gen_compose.sh
Dockerfile.matrix       container for the cross-version upgrade matrix
docker-compose.yml      generated: one test service per release + upgrade-matrix
FEATURES.md VERSIONS.md UPGRADE.md RELEASE_PROCESS.md
```

## Try it (Docker)
```bash
docker compose run --rm test-v1_0_0     # version 1 test environment
docker compose run --rm test-v1_3_0     # latest
docker compose run --rm upgrade-matrix  # every release x every release
scripts/test_all.sh                     # everything; PY_VERSIONS="3.8 3.13" for more Pythons
```
## Try it (no Docker)
```bash
cd releases/v1.3.0
python -m palimpsest append demo.pal order '{"id":1}'
python -m palimpsest verify demo.pal
python -m palimpsest doctor demo.pal
python -m unittest discover -s tests -t . -v
```
Docs: [FEATURES](FEATURES.md) | [VERSIONS](VERSIONS.md) | [UPGRADE](UPGRADE.md) | [RELEASE_PROCESS](RELEASE_PROCESS.md)
