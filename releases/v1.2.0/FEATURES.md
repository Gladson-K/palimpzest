# Palimpsest v1.2.0 - Features

**Theme:** Anchoring trust - seals  |  **Released:** 2026-12-02
**Based on:** v1.1.0

## New in this release
- **HMAC seals** (`palimpsest.seal`) - `palimpsest seal PATH` writes `PATH.seal` containing `{seq, head, mac}` where `mac = HMAC-SHA256(key, "seq:head")`.
- **`palimpsest check-seal PATH`** detects what a bare hash chain cannot:
  - tail **truncation** (journal shorter than sealed record),
  - **full rewrite** by someone without the key (chain recomputed, but head differs from the seal),
  - forged / edited seal files, wrong key.
- Records appended **after** the seal are reported (`appended_since`), so sealing can be periodic.
- Key supplied through `$PALIMPSEST_KEY` (never on the command line).

## Journal format
- Unchanged: writes format 2, reads formats 1-2. **No migration required.**

## Upgrade notes (v1.1.0 -> v1.2.0)
Drop-in. Journals from v1.1.0 are fully compatible in both directions (v1.1.0 can still verify journals touched by v1.2.0; the `.seal` file is simply ignored by v1.1.0).
