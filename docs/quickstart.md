# Quickstart (v1.4)

## Install
```bash
python -m pip install ./releases/v1.4.0
palimpsest --version        # 1.4.0
```

## Five-minute journey
```bash
palimpsest init audit.pal
palimpsest append audit.pal order '{"id":1,"total":10}'
palimpsest append audit.pal order '{"id":2,"total":5}'
palimpsest verify audit.pal             # OK 2 records
palimpsest list audit.pal --json
palimpsest tail audit.pal -n 1
PALIMPSEST_KEY=my-secret palimpsest seal audit.pal
PALIMPSEST_KEY=my-secret palimpsest check-seal audit.pal
palimpsest doctor audit.pal
```

## Upgrade path
```bash
palimpsest doctor old.pal                 # advice: migrate if format 1
palimpsest migrate old.pal                # keeps old.pal.fmt1.bak
PALIMPSEST_KEY=my-secret palimpsest seal old.pal   # re-seal after migration
```

## Recovery
```bash
palimpsest verify audit.pal               # TAMPERED: line N is not valid JSON (torn tail)
palimpsest repair audit.pal               # keeps audit.pal.bad.bak
palimpsest verify audit.pal
```

`--json` may be given before or after the subcommand, e.g. `palimpsest --json verify audit.pal`
or `palimpsest doctor audit.pal --json`.

## Exit codes
`0` OK · `2` usage/format/key missing · `3` tampering/seal failure.

## What this does not do
Not a database, not distributed, no encryption, no key custody service. A seal only helps if the
key stays secret and a valid seal exists. Keep backups protected.
