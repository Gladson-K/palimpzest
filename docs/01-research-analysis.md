# 01 — Research Analysis: Palimpsest

## 1. Problem Statement
Software systems repeatedly face the same question: *"Can I prove this event history was not altered?"*
Typical answers are heavyweight (a database with WAL, a Kafka log with a schema registry, a
blockchain, or a cloud audit service) or fragile (a JSON-lines file that silently breaks when the
payload schema changes or the tool is upgraded).

The specific gap Palimpsest addresses:

- Small teams and edge deployments need **local, dependency-free, append-only evidence** without
  operating infrastructure or paying per-event fees.
- Data written by an old version **must remain readable** after many upgrades; format changes must
  be explicit, testable, and reversible.
- A hash chain alone detects edits but **not rollbacks/truncation** unless a trusted external anchor
  exists. A local HMAC seal covers this without a network service.
- Schema evolution usually means rewriting history. That destroys evidence. An upcaster chain lets
  old payloads be read in the new shape while the bytes on disk stay untouched.

**Research question:** can a stdlib-only, embeddable journal deliver verifiable integrity,
schema evolution across releases, and safe format migration with a small enough surface that it
can be tested exhaustively and understood by one engineer?

## 2. State of the Art
| Approach | Strength | Weakness for the target user |
|---|---|---|
| Kafka log + schema registry | High throughput, mature | Broker + registry operations; not embeddable |
| immudb / Trillian | Cryptographically verifiable | Separate service, Go ecosystem, operational overhead |
| Cloud audit / QLDB-style ledgers | Managed anchoring | Network dependency, recurring cost, data leaves premises |
| SQLite WAL + triggers | Embedded, fast | Tamper detection needs external anchoring; schema migrations rewrite |
| Git / content-addressed storage | Excellent integrity | Awkward as an application append primitive; no per-record schema |
| Event-sourcing libraries | Domain ergonomics | Usually no cross-version on-disk format guarantee |
| Blockchain | Strong decentralised trust | Massive cost/complexity for a single-writer local journal |

**White space:** a *productized, embeddable, verifiable event journal* — zero dependencies,
explicit on-disk format versions with forward rejection, per-record schema versions and upcasters,
atomic reversible migration, and a local HMAC anchor.

## 3. Disciplinary Analysis
| Discipline | Role |
|---|---|
| Distributed systems | append-only log semantics, head/sequence invariants, writer coordination |
| Cryptography | SHA-256 chaining, canonical encoding, HMAC sealing, future Merkle proofs |
| Storage / durability | fsync, atomic replace, crash recovery, partial-write handling |
| Data engineering | schema versions, upcaster chains, format migration |
| Software engineering | CLI ergonomics, packaging, cross-version test matrix |
| Security | threat model, key custody, rollback/truncation detection |
| Product / UX | 5-minute quickstart, honest guarantees and limits |

## 4. Technical Feasibility
Core claim (validated by the shipped v1 code): a hash chain over canonical JSON plus fsync gives
detectable edits, deletions and reordering; a format header with a supported-format whitelist
gives loud failure instead of silent misreading; a backup + atomic replace + re-verify gives safe
migration; an HMAC over `(seq, head)` detects truncation and full rewrites by an attacker without
the key.

Known limitations that drive the roadmap:
- O(n) open/verify/query because the head is derived by scanning the file → tail index, Merkle
  checkpoints.
- No writer coordination in v1 → advisory lock and head re-read under lock.
- Partial trailing line after a crash is reported as tampering → explicit `repair`.
- Python-specific canonical JSON/float semantics → formal wire spec and non-Python verifiers.
- Single HMAC key from an environment variable → key-id / rotation and optional asymmetric seals.

## 5. Market & User Analysis
**Target users:** dev/ops engineers in SMEs, edge/IoT gateways, CI/provenance tooling, internal
audit teams, integrators who need a dependable local evidence log.

**Value:** one prevented "we cannot prove what happened" incident pays for the adoption. Cost is
zero licensing plus a small engineering surface; no cloud dependency and data stays local.

**Positioning:** 1/20 to 1/100 the operational cost of a managed ledger, with a fraction of the
code; deliberately *not* a database and *not* a distributed ledger.

## 6. Research Methodology
- Literature: append-only logs, hash chains, Merkle trees, schema evolution patterns, ISO-style
  audit-trail expectations.
- Experimental: property-style tests for tamper detection; cross-version matrix (every writer
  release × every reader release); hand-built legacy fixtures; crash simulation via truncated files.
- Metrics: detection coverage, false failures on valid data, open/append latency vs journal size,
  cross-version compatibility pass rate, migration reversibility.

## 7. Conclusions
The problem is real and underserved at the small-team/edge tier. The v1 implementation proves the
core approach with 40 tests and 58 cross-version checks. The highest-value next step is *product
hardening* (packaging, concurrency, crash recovery, quickstart) rather than new cryptography —
hence v1.4 is the first planned release. See [07 Version Roadmap](07-version-roadmap.md).
