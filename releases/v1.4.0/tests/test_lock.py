import multiprocessing
import os
import tempfile
import unittest

from palimpsest.journal import Journal


def _worker(path, count):
    j = Journal(path)
    for i in range(count):
        j.append("e", i)


class T(unittest.TestCase):
    @unittest.skipUnless(hasattr(os, "fork"), "requires POSIX fork")
    def test_concurrent_appends_keep_one_chain(self):
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "j.pal")
            Journal(p)
            ctx = multiprocessing.get_context("fork")
            procs = [ctx.Process(target=_worker, args=(p, 25)) for _ in range(4)]
            for proc in procs:
                proc.start()
            for proc in procs:
                proc.join()
            self.assertTrue(all(proc.exitcode == 0 for proc in procs))
            j = Journal(p)
            self.assertEqual(j.verify(), 100)
            self.assertEqual(j.seq, 100)

    def test_stale_handle_refreshes_head(self):
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "j.pal")
            a = Journal(p)
            b = Journal(p)
            b.append("e", 1)
            a.append("e", 2)
            j = Journal(p)
            self.assertEqual(j.verify(), 2)
            records = list(j.records())
            self.assertEqual(records[1]["prev"], records[0]["hash"])


if __name__ == "__main__":
    unittest.main()
