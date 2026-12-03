import os, tempfile, unittest
from palimpsest.journal import Journal, TamperError, JournalError
from palimpsest.seal import seal, check_seal, seal_path

K = b"secret"

class T(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.TemporaryDirectory(); self.p = os.path.join(self.d.name, "j")
        self.j = Journal(self.p)
        for i in range(4): self.j.append("e", i)
    def tearDown(self): self.d.cleanup()

    def test_seal_ok_and_growth(self):
        seal(self.p, K); self.j.append("e", 5)
        self.assertEqual(check_seal(self.p, K), {"sealed_seq": 4, "appended_since": 1})

    def test_truncation_detected(self):
        seal(self.p, K)
        lines = open(self.p).read().splitlines()
        open(self.p, "w").write("\n".join(lines[:3]) + "\n")
        with self.assertRaises(TamperError): check_seal(self.p, K)

    def test_full_rewrite_detected(self):
        seal(self.p, K); os.remove(self.p); j = Journal(self.p)
        for i in range(4): j.append("e", "forged%d" % i)
        with self.assertRaises(TamperError): check_seal(self.p, K)

    def test_wrong_key(self):
        seal(self.p, K)
        with self.assertRaises(TamperError): check_seal(self.p, b"nope")

    def test_forged_seal(self):
        seal(self.p, K); s = open(seal_path(self.p)).read().replace('"seq": 4', '"seq": 3')
        open(seal_path(self.p), "w").write(s)
        with self.assertRaises(TamperError): check_seal(self.p, K)

    def test_missing_seal(self):
        with self.assertRaises(JournalError): check_seal(self.p, K)

    def test_empty_journal_seal(self):
        p = os.path.join(self.d.name, "e"); Journal(p); seal(p, K)
        self.assertEqual(check_seal(p, K)["sealed_seq"], 0)

    def test_cli(self):
        from palimpsest.cli import main
        os.environ["PALIMPSEST_KEY"] = "k"
        self.assertEqual(main(["seal", self.p]), 0)
        self.assertEqual(main(["check-seal", self.p]), 0)
        os.environ["PALIMPSEST_KEY"] = "wrong"
        self.assertEqual(main(["check-seal", self.p]), 3)
        del os.environ["PALIMPSEST_KEY"]
        self.assertEqual(main(["seal", self.p]), 2)

if __name__ == "__main__":
    unittest.main()
