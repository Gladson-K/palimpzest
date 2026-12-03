# AI use disclosure

## Tools and delegation (v1.4 documentation + implementation)
- Tools: opencode (build mode), model `opencode/big-pickle` (2026-12-03).
- Delegated: drafting docs/ analysis and roadmap, v1.4 code/tests, git branch scaffolding.
- Human verification: repository owner to run `python -m unittest`, `scripts/upgrade_matrix.py`,
  Docker builds, review the diff and approve the release tag.
- Data used: synthetic unit-test fixtures only; no personal, health, or confidential data; no
  repository content sent to external services.
- Tier/gate: Tier B; no release or deployment performed by AI.

## Record keeping
Every change that used AI assistance must record the tools/models, delegated work, human
verification, data used, and tier/gate in the commit or PR description. AI output is a draft;
a human is the author of record and is accountable for the merge and tag.
