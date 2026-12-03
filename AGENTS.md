# palimpsest — agent rules

Tier: **B** (integrity claims + production software). See `@governance/RISK-REGISTER.md`.

1. Read `@governance/AGENTS.md`, `POLICY.md`, `DATA-MAP.md`, `SECURITY-BASELINE.md` before changes.
2. Standard library only in core; no network egress, telemetry, or external services without approval.
3. Never commit keys, personal data, or real journals; tests use synthetic fixtures in temp dirs.
4. Every release must keep reading all earlier formats; unknown formats must fail closed (exit 2).
5. After edits run `python -m unittest discover -s tests -t .` in the changed release and
   `python scripts/upgrade_matrix.py`; Docker runs require approval for image pulls.
6. Record AI assistance and human verification in the change description.
7. No push, publish, tag, or deployment without explicit human approval.
