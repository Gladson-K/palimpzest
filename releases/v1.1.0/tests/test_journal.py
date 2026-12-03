import json, os, tempfile, unittest
from palimpsest.journal import Journal, TamperError, FormatError, GENESIS


class Base(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.path = os.path.join(self.dir.name, "j.pal")

    def tearDown(self):
        self.dir.cleanup()

    def rewrite(self, fn):
        with open(self.path) as f:
            lines = f.read().splitlines()
        lines = fn(lines)
        with open(self.path, "w") as f:
            f.write("\n".join(lines) + "\n")


class TestJournal(Base):
    def test_append_and_verify(self):
        j = Journal(self.path)
        j.append("a", {"x": 1}); j.append("b", [1, 2])
        self.assertEqual(j.verify(), 2)

    def test_first_record_links_to_genesis(self):
        self.assertEqual(Journal(self.path).append("a", 1)["prev"], GENESIS)

    def test_persistence_across_reopen(self):
        Journal(self.path).append("a", 1)
        j = Journal(self.path)
        self.assertEqual(j.append("b", 2)["seq"], 2)
        self.assertEqual(j.verify(), 2)

    def test_data_tamper_detected(self):
        j = Journal(self.path); j.append("a", {"amt": 1}); j.append("a", {"amt": 2})
        def mod(ls):
            r = json.loads(ls[1]); r["data"]["amt"] = 999; ls[1] = json.dumps(r); return ls
        self.rewrite(mod)
        with self.assertRaises(TamperError):
            Journal(self.path).verify()

    def test_deleted_record_detected(self):
        j = Journal(self.path)
        for i in range(3):
            j.append("a", i)
        self.rewrite(lambda ls: [ls[0], ls[1], ls[3]])
        with self.assertRaises(TamperError):
            Journal(self.path).verify()

    def test_reordered_records_detected(self):
        j = Journal(self.path)
        for i in range(3):
            j.append("a", i)
        self.rewrite(lambda ls: [ls[0], ls[2], ls[1], ls[3]])
        with self.assertRaises(TamperError):
            Journal(self.path).verify()

    def test_foreign_file_rejected(self):
        with open(self.path, "w") as f:
            f.write('{"hello": 1}\n')
        with self.assertRaises(FormatError):
            Journal(self.path)

    def test_future_format_rejected(self):
        with open(self.path, "w") as f:
            f.write('{"palimpsest":99}\n')
        with self.assertRaises(FormatError):
            Journal(self.path)

    def test_unicode_payload(self):
        j = Journal(self.path); j.append("t", {"s": "h\u00e9llo \u2713"})
        self.assertEqual(Journal(self.path).verify(), 1)


class TestCli(Base):
    def run_cli(self, *a):
        from palimpsest.cli import main
        return main(list(a))

    def test_roundtrip(self):
        self.assertEqual(self.run_cli("append", self.path, "evt", '{"k":1}'), 0)
        self.assertEqual(self.run_cli("verify", self.path), 0)
        self.assertEqual(self.run_cli("list", self.path), 0)

    def test_tamper_exit_code(self):
        self.run_cli("append", self.path, "evt", "1")
        self.rewrite(lambda ls: [ls[0], ls[1].replace('"data":1', '"data":2')])
        self.assertEqual(self.run_cli("verify", self.path), 3)

    def test_bad_json_exit_code(self):
        self.assertEqual(self.run_cli("append", self.path, "evt", "{oops"), 2)


if __name__ == "__main__":
    unittest.main()
