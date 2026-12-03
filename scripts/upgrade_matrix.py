#!/usr/bin/env python3
"""Cross-version compatibility matrix.

For every pair (writer release W, reader release R):
  * W creates a journal and appends 2 records.
  * R must read it iff W's format <= R's max supported format; otherwise R must fail
    cleanly (exit 2, no traceback) -- the "forward-compat guard".
  * When readable, R appends one record and W-or-newer verifies the result.
Finally every old-format journal is migrated by the newest release and re-verified by all
releases that support the resulting format.
Discovers releases automatically, so new releases are covered with zero edits.
Usage: upgrade_matrix.py [releases_dir]
"""
import os, re, subprocess, sys, tempfile

ROOT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), "..", "releases")
ROOT = os.path.abspath(ROOT)
vkey = lambda v: tuple(int(x) for x in v[1:].split("."))
REL = sorted((d for d in os.listdir(ROOT) if re.fullmatch(r"v\d+\.\d+\.\d+", d)), key=vkey)


def run(rel, *args):
    env = dict(os.environ, PYTHONPATH=os.path.join(ROOT, rel), PYTHONDONTWRITEBYTECODE="1")
    return subprocess.run([sys.executable, "-m", "palimpsest", *args], env=env,
                          capture_output=True, text=True)


def caps(rel):
    env = dict(os.environ, PYTHONPATH=os.path.join(ROOT, rel))
    out = subprocess.run([sys.executable, "-c",
        "from palimpsest.journal import Journal,SUPPORTED_FORMATS as S;print(Journal.FORMAT,max(S))"],
        env=env, capture_output=True, text=True, check=True).stdout.split()
    return int(out[0]), int(out[1])  # (format written, max format readable)


CAP = {r: caps(r) for r in REL}
fails, checks = [], 0


def expect(cond, msg):
    global checks
    checks += 1
    if not cond:
        fails.append(msg)


with tempfile.TemporaryDirectory() as tmp:
    for w in REL:
        for r in REL:
            p = os.path.join(tmp, "%s__%s.pal" % (w, r))
            for i in range(2):
                assert run(w, "append", p, "evt", '{"i":%d}' % i).returncode == 0
            res = run(r, "verify", p)
            if CAP[w][0] <= CAP[r][1]:
                expect(res.returncode == 0, "%s cannot read journal written by %s: %s" % (r, w, res.stderr.strip()))
                ap = run(r, "append", p, "evt", '{"i":2}')
                expect(ap.returncode == 0, "%s cannot append to %s journal: %s" % (r, w, ap.stderr.strip()))
                reader = w if vkey(w) >= vkey(r) else r
                expect(run(reader, "verify", p).returncode == 0, "post-append verify failed (%s->%s)" % (w, r))
            else:
                expect(res.returncode == 2 and "Traceback" not in res.stderr,
                       "%s must reject %s journal cleanly (got %d)" % (r, w, res.returncode))
    # migration path: oldest-format journals -> newest migrate -> everyone able verifies
    newest = REL[-1]
    if "migrate" in run(newest, "--help").stdout:
        for w in REL:
            p = os.path.join(tmp, "mig_%s.pal" % w)
            for i in range(3):
                run(w, "append", p, "evt", '{"i":%d}' % i)
            m = run(newest, "migrate", p)
            expect(m.returncode == 0, "migrate failed for %s journal: %s" % (w, m.stderr.strip()))
            for r in REL:
                if CAP[newest][0] <= CAP[r][1]:
                    expect(run(r, "verify", p).returncode == 0, "%s cannot verify migrated %s journal" % (r, w))

print("releases:", ", ".join(REL))
print("checks run: %d, failures: %d" % (checks, len(fails)))
for f in fails:
    print("  FAIL:", f)
sys.exit(1 if fails else 0)
