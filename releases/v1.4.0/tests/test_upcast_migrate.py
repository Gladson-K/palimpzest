import json, os, tempfile, unittest
from palimpsest.journal import Journal, TamperError, canon, chain_hash, GENESIS
from palimpsest.registry import UpcasterRegistry, UpcastError
from palimpsest.migrate import migrate


def make_format1(path, n=3):
    """Hand-build a genuine v1.0.0-style journal (no 'sv')."""
    prev = GENESIS
    with open(path, "w") as f:
        f.write('{"palimpsest":1}\n')
        for i in range(1, n + 1):
            body = {"seq": i, "ts": float(i), "type": "user", "data": {"name": "n%d" % i}}
            h = chain_hash(prev, body)
            f.write(canon(dict(body, prev=prev, hash=h)) + "\n"); prev = h


class T(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.TemporaryDirectory(); self.p = os.path.join(self.d.name, "j")
        self.reg = UpcasterRegistry()
        @self.reg.register("user", 1)
        def _(d): return {"first": d["name"], "last": ""}
        @self.reg.register("user", 2)
        def _(d): d = dict(d); d["email"] = None; return d

    def tearDown(self): self.d.cleanup()

    def test_new_journal_is_format2_with_sv(self):
        j = Journal(self.p); r = j.append("user", {"name": "a"}, registry=self.reg)
        self.assertEqual((j.format, r["sv"]), (2, 3)); self.assertEqual(j.verify(), 1)

    def test_upcast_chain(self):
        j = Journal(self.p); j.append("user", {"name": "a"}, sv=1)
        rec = list(j.read(self.reg))[0]
        self.assertEqual(rec["sv"], 3)
        self.assertEqual(rec["data"], {"first": "a", "last": "", "email": None})

    def test_read_without_registry_is_raw(self):
        j = Journal(self.p); j.append("user", {"name": "a"}, sv=1)
        self.assertEqual(list(j.read())[0]["data"], {"name": "a"})

    def test_future_schema_rejected(self):
        j = Journal(self.p); j.append("user", {}, sv=9)
        with self.assertRaises(UpcastError): list(j.read(self.reg))

    def test_duplicate_upcaster_rejected(self):
        with self.assertRaises(UpcastError):
            self.reg.register("user", 1)(lambda d: d)

    def test_reads_legacy_format1_file(self):
        make_format1(self.p); j = Journal(self.p)
        self.assertEqual((j.format, j.verify()), (1, 3))
        self.assertEqual(list(j.read(self.reg))[0]["sv"], 3)

    def test_append_to_format1_stays_format1(self):
        make_format1(self.p); j = Journal(self.p); r = j.append("user", {"name": "z"})
        self.assertNotIn("sv", r); self.assertEqual(Journal(self.p).verify(), 4)

    def test_migrate(self):
        make_format1(self.p)
        self.assertEqual(migrate(self.p), 3)
        j = Journal(self.p)
        self.assertEqual((j.format, j.verify()), (2, 3))
        self.assertTrue(os.path.exists(self.p + ".fmt1.bak"))
        self.assertEqual([r["data"]["name"] for r in j.read()], ["n1", "n2", "n3"])

    def test_migrate_idempotent(self):
        make_format1(self.p); migrate(self.p); self.assertEqual(migrate(self.p), 0)

    def test_migrate_refuses_tampered(self):
        make_format1(self.p)
        s = open(self.p).read().replace("n2", "XX"); open(self.p, "w").write(s)
        with self.assertRaises(TamperError): migrate(self.p)
        self.assertFalse(os.path.exists(self.p + ".fmt1.bak"))

    def test_appending_after_migrate(self):
        make_format1(self.p); migrate(self.p)
        j = Journal(self.p); self.assertEqual(j.append("user", {"name": "q"})["sv"], 1)
        self.assertEqual(j.verify(), 4)

    def test_cli_migrate(self):
        from palimpsest.cli import main
        make_format1(self.p)
        self.assertEqual(main(["migrate", self.p]), 0); self.assertEqual(main(["verify", self.p]), 0)

if __name__ == "__main__":
    unittest.main()
