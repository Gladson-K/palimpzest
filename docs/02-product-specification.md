# 02 — Product Specification

## Product: Palimpsest v1.4 (quick product)
A local, installable command-line journal that lets a user *prove* an event history was not
altered, upgrade the tool across releases, and evolve payload schemas without rewriting history.

## Personas
- **Ops engineer (primary):** needs an audit trail for a local service; must explain to an auditor
  why the file can be trusted.
- **Edge/IoT developer:** writes events on a device with no cloud and no database.
- **Maintainer of long-lived data:** must upgrade tooling over years without losing readability.

## User Journey (≤ 5 minutes)
```bash
pip install ./releases/v1.4.0
palimpsest init audit.pal
palimpsest append audit.pal order '{"id":1}'
palimpsest verify audit.pal
PALIMPSEST_KEY=secret palimpsest seal audit.pal
PALIMPSEST_KEY=secret palimpsest check-seal audit.pal
palimpsest doctor audit.pal
```

## Functional Requirements
| ID | Requirement | Priority | Status |
|---|---|---|---|
| FR-1 | Append records; hash chain detects edit/delete/reorder | Must | v1.0.0 |
| FR-2 | Header-based format version; unknown formats rejected with exit 2 | Must | v1.0.0 |
| FR-3 | Per-record schema version + upcaster registry | Must | v1.1.0 |
| FR-4 | Format 1→2 migration with backup and atomic swap | Must | v1.1.0 |
| FR-5 | HMAC seal for truncation/rewrite detection | Must | v1.2.0 |
| FR-6 | query / stats / fold / doctor | Must | v1.3.0 |
| FR-7 | Installable package + console script | Must | v1.4.0 |
| FR-8 | `init`, `tail`, `repair` commands | Must | v1.4.0 |
| FR-9 | Concurrent appenders keep a single valid chain | Must | v1.4.0 |
| FR-10 | `--json` stable machine output | Should | v1.4.0 |
| FR-11 | Tail index / O(1) open | Must | v1.5.0 (planned) |
| FR-12 | Merkle inclusion proofs | Must | v2.0.0 (planned) |
| FR-13 | Local read-only HTTP API + JSONL exchange | Should | v2.1.0 (planned) |

## Non-Functional Requirements
- **Dependencies:** standard library only for core; optional extras only for asymmetric crypto.
- **Python:** >= 3.8.
- **Durability:** every append is flushed and fsynced; migration and repair use atomic replace.
- **Compatibility:** every release reads all earlier formats; unknown formats fail loudly (exit 2).
- **Testability:** all releases run `unittest`; `scripts/upgrade_matrix.py` covers release pairs.
- **Usability:** core journey from install to verified seal in five minutes.

## Out of Scope (do not claim)
Distributed consensus, certified audit/compliance evidence, medical or safety functions, remote
write APIs, encryption of payloads, key custody service.

## Acceptance Criteria (v1.4)
- `pip install ./releases/v1.4.0` exposes `palimpsest` and `--version` prints `1.4.0`.
- 100 concurrent appends produce one chain of 100 verified records.
- A truncated/crash-torn tail is recovered by `repair` with a backup kept.
- All inherited tests plus new v1.4 tests pass; upgrade matrix stays green.
