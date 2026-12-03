import json, os, tempfile, unittest
from palimpsest.journal import Journal
from palimpsest.query import select, fold, stats
from palimpsest.doctor import diagnose
from palimpsest.seal import seal

class T(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.TemporaryDirectory(); self.p = os.path.join(self.d.name, "j")
        j = Journal(self.p)
        j.append("dep", {"amt": 10}, ts=1.0); j.append("wd", {"amt": 4}, ts=2.0); j.append("dep", {"amt": 5}, ts=3.0)
        self.j = j
    def tearDown(self): self.d.cleanup()

    def test_select(self):
        r = lambda **k: [x["seq"] for x in select(self.j.read(), **k)]
        self.assertEqual(r(type="dep"), [1, 3]); self.assertEqual(r(since=2.0, until=2.5), [2])
        self.assertEqual(r(contains="'amt': 5"), [3])

    def test_contains_canonical_json(self):
        r = lambda **k: [x["seq"] for x in select(self.j.read(), **k)]
        self.assertEqual(r(contains='"amt":5'), [3])

    def test_fold_balance(self):
        red = {"dep": lambda s, d: {"bal": s.get("bal", 0) + d["amt"]},
               "wd": lambda s, d: {"bal": s.get("bal", 0) - d["amt"]}}
        self.assertEqual(fold(self.j.read(), red), {"bal": 11})

    def test_stats(self):
        s = stats(self.j.read())
        self.assertEqual((s["records"], s["types"], s["first_ts"], s["last_ts"]), (3, {"dep": 2, "wd": 1}, 1.0, 3.0))

    def test_doctor_healthy_sealed(self):
        seal(self.p, b"k"); r = diagnose(self.p, b"k")
        self.assertEqual((r["status"], r["records"]), ("healthy", 3)); self.assertEqual(r["seal"]["sealed_seq"], 3)

    def test_doctor_tampered(self):
        txt = open(self.p).read().replace('"amt":10', '"amt":99')
        open(self.p, "w").write(txt)
        self.assertEqual(diagnose(self.p)["status"], "tampered")

    def test_doctor_unreadable_future_format(self):
        open(self.p, "w").write('{"palimpsest":42}\n')
        r = diagnose(self.p); self.assertEqual(r["status"], "unreadable"); self.assertIn("upgrade", r["advice"])

    def test_doctor_format1_advice(self):
        from tests.test_upcast_migrate import make_format1
        make_format1(self.p); self.assertIn("migrate", diagnose(self.p)["advice"])

    def test_cli(self):
        from palimpsest.cli import main
        for c in (["query", self.p, "--type", "wd"], ["stats", self.p], ["doctor", self.p]):
            self.assertEqual(main(c), 0)

if __name__ == "__main__":
    unittest.main()
