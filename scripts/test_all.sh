#!/usr/bin/env bash
# Build + test every release in Docker, then the cross-version upgrade matrix.
#   scripts/test_all.sh                       # Python 3.12
#   PY_VERSIONS="3.8 3.10 3.13" scripts/test_all.sh
set -euo pipefail
cd "$(dirname "$0")/.."
PY_VERSIONS="${PY_VERSIONS:-3.12}"
for py in $PY_VERSIONS; do
  for d in $(ls releases | grep -E '^v[0-9]+\.[0-9]+\.[0-9]+$' | sort -V); do
    echo "=== $d on Python $py ==="
    docker build -q --build-arg PYTHON_VERSION="$py" -t "palimpsest-test:${d#v}-py$py" "releases/$d" >/dev/null
    docker run --rm "palimpsest-test:${d#v}-py$py"
  done
  echo "=== upgrade matrix on Python $py ==="
  docker build -q --build-arg PYTHON_VERSION="$py" -f Dockerfile.matrix -t "palimpsest-matrix:py$py" . >/dev/null
  docker run --rm "palimpsest-matrix:py$py"
done
echo "ALL GREEN"
