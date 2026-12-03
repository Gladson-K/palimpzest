#!/usr/bin/env bash
# Scaffold the next release from the newest one.
#   scripts/new_release.sh 1.4.0 "One-line theme"
set -euo pipefail
cd "$(dirname "$0")/.."
NEW="${1:?usage: new_release.sh X.Y.Z \"theme\"}"; THEME="${2:-TBD}"
[[ "$NEW" =~ ^[0-9]+\.[0-9]+\.[0-9]+$ ]] || { echo "version must be X.Y.Z"; exit 1; }
LATEST=$(ls releases | grep -E '^v[0-9]+\.[0-9]+\.[0-9]+$' | sort -V | tail -1); OLD=${LATEST#v}
[ "$(printf '%s\n%s\n' "$OLD" "$NEW" | sort -V | tail -1)" = "$NEW" ] && [ "$OLD" != "$NEW" ] || { echo "$NEW must be greater than $OLD"; exit 1; }
cp -r "releases/$LATEST" "releases/v$NEW"
find "releases/v$NEW" -name __pycache__ -prune -exec rm -rf {} +
sed -i "s/$OLD/$NEW/" "releases/v$NEW/palimpsest/__init__.py" "releases/v$NEW/pyproject.toml"
DATE=$(date +%F)
cat > "releases/v$NEW/FEATURES.md" <<MD
# Palimpsest v$NEW - Features

**Theme:** $THEME
**Based on:** v$OLD  |  **Released:** $DATE

## New in this release
- TODO

## Inherited (unchanged) from earlier releases
See [../v$OLD/FEATURES.md](../$LATEST/FEATURES.md).

## Journal format
- Writes format: TODO (unchanged = same as v$OLD)
- Reads formats: TODO

## Upgrade notes
- TODO (from v$OLD -> v$NEW)
MD
cat > "releases/v$NEW/TESTING.md" <<MD
# Palimpsest v$NEW - Test Environment

| Item | Value |
|---|---|
| Base image | \`python:\${PYTHON_VERSION}-slim\` (default 3.12; supported >= 3.8) |
| Dependencies | none (standard library only) |
| Run | \`docker compose run --rm test-v${NEW//./_}\` |
| Standalone | \`docker build -t pal-$NEW releases/v$NEW && docker run --rm pal-$NEW\` |

## Test inventory
- Inherited from v$OLD: all suites in \`tests/\`
- New in v$NEW: TODO

## Expected result
\`Ran N tests ... OK\`  (fill in N)

## Compatibility gates
\`scripts/upgrade_matrix.py\` must pass with v$NEW included.
MD
echo "| v$NEW | $DATE | $THEME | TODO | TODO | TODO |" >> VERSIONS.md
scripts/gen_compose.sh
echo "Scaffolded releases/v$NEW. Next: implement, add tests, fill FEATURES.md/TESTING.md, UPGRADE.md, then scripts/test_all.sh"
