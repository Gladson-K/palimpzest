# 04 — Journal Format

## Canonical JSON (normative)
`canon(obj) = json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False)`
UTF-8 bytes of that string are hashed. Floats use Python's `repr` semantics; non-Python readers
must reproduce them (see [Merkle/verifier work](07-version-roadmap.md#devversion21--v210)).

## Header
First line: `{"palimpsest": <int>}` followed by `\n`. A missing, malformed, or unsupported value
**must** raise `FormatError` (CLI exit 2). The tool must never guess a format.

## Record
Format 1:
```json
{"seq":1,"ts":1764700000.1,"type":"evt","data":{},"prev":"000...0","hash":"ab..."}
```
Format 2 adds `"sv"` (integer schema version) **before** `prev`/`hash` in the hashed body:
```json
{"seq":1,"ts":1764700000.1,"type":"evt","data":{},"sv":1,"prev":"000...0","hash":"ab..."}
```
`body_of` removes only `prev` and `hash` before hashing, so additional keys would be hashed too.

## Chain
- `GENESIS = "0" * 64`
- `hash_n = SHA256(prev_n + canon(body_n))`, `prev_1 = GENESIS`, `prev_n = hash_(n-1)`.
- `verify` checks line JSON, `seq == n`, `prev` link, and recomputed hash; first failure is fatal.

## Format support policy
| Writer version | Writes | Reads |
|---|---|---|
| v1.0.0 | 1 | 1 |
| v1.1.0–v1.3.0 | 2 | 1–2 |
| v1.4.0 | 2 | 1–2 |
| v2.0.0 (planned) | 3 | 1–3 |

## Migration rules
1. Verify before writing anything.
2. Keep `<path>.fmt1.bak` (or `.fmt2.bak` for later steps).
3. Write `<path>.tmp`, flush + fsync, `os.replace(tmp, path)`, re-open and re-verify.
4. Migration changes hashes → seals must be recreated; externally stored head hashes must be updated.
5. Migration is idempotent; a second run returns 0.

## Seal file
`<path>.seal`: `{"seq": <int>, "head": "<hex>", "mac": "<hex>"}` where
`mac = HMAC-SHA256(key, "<seq>:<head>")`. Check: MAC first, then `seq <= total`, then head at
`seq` matches. Appends after sealing are allowed and reported as `appended_since`.

## Planned format 3 (not shipped)
Merkle checkpoints every N records, `prove <seq>` returning an inclusion path, and partial
verification `verify --from/--to`. Format 3 must keep reading 1–2 and ship `migrate` 2→3.
