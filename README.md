# Palimpsest

A tamper-evident, append-only event journal with **built-in schema evolution and format migration** - designed so that old data stays readable across many releases.
(A *palimpsest* is a manuscript written over earlier writing; here, history is never erased, only layered and verifiable.)

## Layout
```
releases/vX.Y.Z/        complete, self-contained release: palimpsest/ tests/ Dockerfile docker-compose.yml FEATURES.md TESTING.md
scripts/                test_all.sh  upgrade_matrix.py  new_release.sh  gen_compose.sh
Dockerfile.matrix       container for the cross-version upgrade matrix
docker-compose.yml      generated: one test service per release + upgrade-matrix
docs/                   research, product spec, architecture, format, threat model, testing, roadmap, quickstart
FEATURES.md VERSIONS.md UPGRADE.md RELEASE_PROCESS.md
```

## Try it (Docker)
```bash
docker compose run --rm test-v1_0_0     # version 1 foundation
docker compose run --rm test-v1_4_0     # latest
docker compose run --rm upgrade-matrix  # every release x every release
scripts/test_all.sh                     # everything; PY_VERSIONS="3.8 3.13" for more Pythons
```

## Try it (no Docker)
```bash
cd releases/v1.4.0
python -m palimpsest init demo.pal
python -m palimpsest append demo.pal order '{"id":1}'
python -m palimpsest verify demo.pal
python -m palimpsest doctor demo.pal
python -m unittest discover -s tests -t . -v
```

## Install
```bash
python -m pip install ./releases/v1.4.0
palimpsest --version
```

## Branches
`main <- develop <- dev/version1.0 … dev/version1.4` (see `docs/08-release-and-branching.md`).

Docs: [index](docs/00-index.md) | [research](docs/01-research-analysis.md) | [product](docs/02-product-specification.md) | [architecture](docs/03-system-architecture.md) | [format](docs/04-journal-format.md) | [threat model](docs/05-threat-model.md) | [roadmap](docs/07-version-roadmap.md) | [quickstart](docs/quickstart.md) | [FEATURES](FEATURES.md) | [VERSIONS](VERSIONS.md) | [UPGRADE](UPGRADE.md) | [RELEASE_PROCESS](RELEASE_PROCESS.md)

## Governance
Tier B (integrity claims + production software). AI-assisted changes record tool, delegated work and human verification in `AI-USE.md`. No secrets or personal data in tests; no push, publish, tag or deployment without explicit human approval.
