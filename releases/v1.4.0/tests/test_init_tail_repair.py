import contextlib
import io
import json
import os
import tempfile
import unittest

from palimpsest.cli import main
from palimpsest.journal import Journal, JournalError, TamperError, create
from palimpsest.repair import repair


class T(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.TemporaryDirectory()
        self.p = os.path.join(self.d.name, "j.pal")

    def tearDown(self):
        self.d.cleanup()

    def test_init_creates_format2(self):
        j = create(self.p)
        self.assertEqual((j.format, j.verify()), (2, 0))
        j.append("a", {"x": 1})
        self.assertEqual(j.verify(), 1)

    def test_init_respects_format(self):
        j = create(self.p, 1)
        self.assertEqual(j.format, 1)
        self.assertNotIn("sv", j.append("a", 1))

    def test_init_refuses_existing(self):
        create(self.p)
        with self.assertRaises(JournalError):
            create(self.p)

    def test_tail_last_n(self):
        j = Journal(self.p)
        for i in range(5):
            j.append("e", i, ts=float(i))
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            self.assertEqual(main(["tail", self.p, "-n", "2"]), 0)
        rows = [json.loads(line) for line in out.getvalue().splitlines()]
        self.assertEqual([r["seq"] for r in rows], [4, 5])

    def test_repair_torn_tail(self):
        j = Journal(self.p)
        for i in range(3):
            j.append("e", i)
        with open(self.p, "a", encoding="utf-8") as f:
            f.write('{"seq":4,"ts":1.0,')
        self.assertEqual(repair(self.p), 1)
        self.assertEqual(Journal(self.p).verify(), 3)
        self.assertTrue(os.path.exists(self.p + ".bad.bak"))

    def test_repair_noop_on_clean(self):
        Journal(self.p)
        Journal(self.p).append("e", 1)
        self.assertEqual(repair(self.p), 0)
        self.assertFalse(os.path.exists(self.p + ".bad.bak"))

    def test_repair_refuses_midfile_tamper(self):
        j = Journal(self.p)
        for i in range(3):
            j.append("e", i)
        lines = open(self.p).read().splitlines()
        r = json.loads(lines[1])
        r["data"] = 99
        lines[1] = json.dumps(r)
        with open(self.p, "w") as f:
            f.write("\n".join(lines) + "\n")
        with self.assertRaises(TamperError):
            repair(self.p)
        self.assertFalse(os.path.exists(self.p + ".bad.bak"))

    def test_cli_json_verify(self):
        Journal(self.p).append("e", 1)
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            self.assertEqual(main(["--json", "verify", self.p]), 0)
        self.assertEqual(json.loads(out.getvalue()), {"ok": True, "records": 1})

    def test_cli_init_tail_repair(self):
        self.assertEqual(main(["init", self.p]), 0)
        self.assertEqual(main(["append", self.p, "e", "1"]), 0)
        self.assertEqual(main(["repair", self.p]), 0)
        self.assertEqual(main(["--json", "tail", self.p]), 0)


if __name__ == "__main__":
    unittest.main()
