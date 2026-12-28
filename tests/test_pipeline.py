import csv, sqlite3, sys, tempfile, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from pipeline import run_pipeline
from generate_data import generate

class TestPipeline(unittest.TestCase):
    def setUp(self):
        self.dir = Path(tempfile.mkdtemp())
        self.csv = self.dir / "in.csv"; self.db = self.dir / "t.db"; self.q = self.dir / "q.csv"
        generate(self.csv, rows=1000, seed=7)

    def test_quarantine_and_load(self):
        s = run_pipeline(self.csv, self.db, self.q)
        self.assertEqual(s.rows_in, 1000)
        self.assertEqual(s.rows_loaded + s.rows_quarantined + s.duplicates_skipped >= 1000, True)
        self.assertGreater(s.rows_quarantined, 0)
        con = sqlite3.connect(self.db)
        self.assertEqual(con.execute("SELECT COUNT(*) FROM events").fetchone()[0], s.rows_loaded)

    def test_idempotent_rerun(self):
        run_pipeline(self.csv, self.db, self.q)
        con = sqlite3.connect(self.db); before = con.execute("SELECT COUNT(*) FROM events").fetchone()[0]
        s2 = run_pipeline(self.csv, self.db, self.q)
        after = con.execute("SELECT COUNT(*) FROM events").fetchone()[0]
        self.assertEqual(before, after)          # no duplicate rows on re-run
        self.assertEqual(s2.rows_loaded, 0)      # everything already present

if __name__ == "__main__":
    unittest.main()
