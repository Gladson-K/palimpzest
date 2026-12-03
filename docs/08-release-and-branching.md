# 08 — Release & Branching

## Branch hierarchy
```
main  ◄── develop  ◄── dev/version1.0
                    ◄── dev/version1.1
                    ◄── dev/version1.2
                    ◄── dev/version1.3
                    ◄── dev/version1.4   (current implementation)
                    ◄── dev/version1.5   (planned)
                    ◄── dev/version2.0   (planned)
                    ...
```
- `main`: tagged releases only, protected.
- `develop`: integration of completed version branches.
- `dev/versionX.Y`: one branch per roadmap version, cut from `develop`.
- `feature/<slug>`: optional short-lived branch off a version branch.

## Flow
1. `git checkout develop && git checkout -b dev/versionX.Y`
2. Implement in `releases/vX.Y.0/`, add tests, update docs.
3. Merge `--no-ff` into `develop`; run `scripts/test_all.sh`.
4. `git checkout -b release/X.Y develop`; final version bump; merge to `main`; tag `vX.Y.0`.
5. Back-merge `main` into `develop`; delete release branch.

## Scaffolding a release
`scripts/new_release.sh X.Y.0 "Theme"` copies the newest release, bumps versions, creates
FEATURES/TESTING templates, appends `VERSIONS.md`, and regenerates `docker-compose.yml`.

## Release checklist
- [ ] release tests green in Docker
- [ ] upgrade matrix green (all release pairs + migration paths)
- [ ] FEATURES.md / TESTING.md / docs filled
- [ ] UPGRADE.md and VERSIONS.md updated
- [ ] LICENSE / AI-USE disclosure present
- [ ] git tag `vX.Y.0`

## Governance
Tier B: normal review + tests, threat model, secret scan, SBOM/dependency check, AI-use disclosure.
No publish, push, deployment, or external service contact without named human approval.
