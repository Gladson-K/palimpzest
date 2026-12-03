# Security policy

## Supported use
Palimpsest is a local tamper-evident journal. It is not a database, a distributed ledger, an
encryption tool, or a certified audit/compliance product.

## Key handling
- The HMAC key is read only from `$PALIMPSEST_KEY`; never pass it in argv or commit it.
- Loss of the key means existing seals cannot be checked; rotate by re-sealing after verification.
- Anyone with the key can forge a seal; keep it outside the repository.

## Reporting
Report suspected vulnerabilities or data leakage privately to the repository owner. Preserve the
diff and logs; do not publish exploit details until a fix is reviewed.

## Verification before release
- All inherited unit suites + new suites green.
- `scripts/upgrade_matrix.py` green (all release pairs and migration paths).
- Secret scan of the diff; no `.env`, keys, or personal data.
- Threat model reviewed; Tier B disclosure recorded in `AI-USE.md`.
