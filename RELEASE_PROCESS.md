# Releasing a new Palimpsest version (supports an unlimited release train)

```bash
scripts/new_release.sh 1.4.0 "Short theme"   # copies newest release, bumps version,
                                             # creates FEATURES.md + TESTING.md templates,
                                             # appends VERSIONS.md row, regenerates docker-compose.yml
```
Then:
1. Implement in `releases/v1.4.0/palimpsest/`. Add tests in `releases/v1.4.0/tests/` (old suites are inherited - keep them green).
2. If the on-disk format changes: bump `Journal.FORMAT` and `SUPPORTED_FORMATS`, keep reading old formats, ship `migrate`, and add a hand-built old-format fixture test.
3. Fill in `FEATURES.md` / `TESTING.md` of the release, the root `FEATURES.md` matrix, `VERSIONS.md`, and `UPGRADE.md`.
4. Gate: `scripts/test_all.sh` (all releases + `scripts/upgrade_matrix.py`); for wide coverage `PY_VERSIONS="3.8 3.10 3.12 3.13" scripts/test_all.sh`.

The upgrade matrix **auto-discovers** releases and their capabilities (`Journal.FORMAT`, `SUPPORTED_FORMATS`), so a new release is covered without editing the script.

## Release checklist
- [ ] release tests green in Docker  - [ ] upgrade matrix green  - [ ] FEATURES/TESTING filled  - [ ] UPGRADE.md updated  - [ ] VERSIONS.md row complete  - [ ] git tag `vX.Y.Z`
