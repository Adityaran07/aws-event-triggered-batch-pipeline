"""Fault-injection and ablation tests (stdlib unittest)."""
import csv, sys, tempfile, unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "experiments"))
from pipeline import run_pipeline
from analyze import summarise, bootstrap_median_ci
from cost_model import lambda_cost, cost_per_gb

HEADER = ["event_id", "timestamp", "symbol", "price", "volume"]
ROWS = [
    ["E1", "2026-01-01T09:15:00", "TCS", "100.5", "10"],
    ["E2", "2026-01-01T09:15:01", "INFY", "", "20"],          # missing price
    ["E1", "2026-01-01T09:15:02", "TCS", "101.0", "10"],      # duplicate id
    ["E3", "2026-01-01T09:15:03", "SBIN", "not_a_price", "5"],  # type error
    ["E4", "2026-01-01T09:15:04", "ITC", "-3", "5"],          # invalid price
    ["E5", "2026-01-01T09:15:05", "LT", "50", "-7"],          # invalid volume
    ["E6", "2026-01-01T09:15:06", "", "50", "7"],             # missing symbol
]

def write_csv(path, header=HEADER, rows=ROWS):
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f); w.writerow(header); w.writerows(rows)

class TestFaultInjection(unittest.TestCase):
    def setUp(self):
        self.dir = Path(tempfile.mkdtemp())
        self.data = self.dir / "data.csv"; write_csv(self.data)
        self.db = str(self.dir / "db.sqlite"); self.q = str(self.dir / "q.csv")

    def test_quarantine_reasons(self):
        s = run_pipeline(str(self.data), self.db, self.q)
        self.assertEqual((s.rows_in, s.rows_loaded, s.rows_quarantined), (7, 1, 6))
        reasons = [r["reason"] for r in csv.DictReader(open(self.q))]
        self.assertEqual(reasons, ["missing_price", "duplicate_event_id",
                                   "type_error", "invalid_price",
                                   "invalid_volume", "missing_symbol"])
        self.assertEqual(s.quarantine_by_reason,
                         {r: 1 for r in reasons})
        self.assertEqual(s.table_rows_after, 1)

    def test_idempotent_rerun_loads_zero(self):
        run_pipeline(str(self.data), self.db, self.q)
        s2 = run_pipeline(str(self.data), self.db, self.q)
        self.assertEqual(s2.rows_loaded, 0)

    def test_no_idempotency_truly_duplicates(self):
        # Plain INSERT into events_nopk (no PK): rerun appends a 2nd copy.
        import sqlite3
        s1 = run_pipeline(str(self.data), self.db, self.q, idempotent=False)
        s2 = run_pipeline(str(self.data), self.db, self.q, idempotent=False)
        self.assertEqual(s2.rows_loaded, s1.rows_loaded)
        self.assertEqual(s2.table_rows_after, 2 * s1.rows_loaded)
        con = sqlite3.connect(self.db)
        self.assertEqual(con.execute(
            "SELECT COUNT(*) FROM events").fetchone()[0], 0)
        dup = con.execute("SELECT COUNT(*) FROM (SELECT event_id FROM "
                          "events_nopk GROUP BY event_id "
                          "HAVING COUNT(*) > 1)").fetchone()[0]
        self.assertEqual(dup, s1.rows_loaded)

    def test_no_validation_still_quarantines_unloadable(self):
        s = run_pipeline(str(self.data), self.db, self.q, validate_enabled=False)
        self.assertGreaterEqual(s.rows_quarantined, 2)  # missing + type error
        # Semantic faults parse cleanly, so without validation they load:
        # E4 invalid price, E5 invalid volume, E6 missing symbol.
        self.assertEqual(s.rows_loaded, 4)
        self.assertEqual(s.quarantine_by_reason, {"load_type_error": 2})
        self.assertEqual(s.duplicates_skipped, 1)  # PK blocks in-file dup

    def test_schema_drift_missing_column(self):
        drift = self.dir / "drift.csv"
        write_csv(drift, header=["event_id", "timestamp", "symbol", "volume"],
                  rows=[["E9", "2026-01-01T09:15:00", "TCS", "10"]])
        s = run_pipeline(str(drift), self.db, self.q)
        self.assertEqual((s.rows_loaded, s.rows_quarantined), (0, 1))

    def test_partial_corrupt_file(self):
        bad = self.dir / "bad.csv"
        bad.write_text("event_id,timestamp,symbol,price,volume\n"
                       "E1,2026-01-01T09:15:00,TCS,100,10\nE2,trunc",
                       encoding="utf-8")
        s = run_pipeline(str(bad), self.db, self.q)
        self.assertEqual(s.rows_loaded, 1)
        self.assertEqual(s.rows_quarantined, 1)

class TestAnalysisAndCost(unittest.TestCase):
    def test_bootstrap_ci_brackets_median(self):
        lo, hi = bootstrap_median_ci([1.0, 1.1, 0.9, 1.2, 1.05])
        self.assertLessEqual(lo, 1.05); self.assertGreaterEqual(hi, 1.05)

    def test_summarise_groups(self):
        rec = {"mode": "local", "config": "full", "rows": 10,
               "first_run": {"runtime_sec": 1.0, "rows_loaded": 9,
                             "rows_quarantined": 1},
               "rerun": {"rows_loaded": 0, "duplicates_skipped": 9}}
        out = summarise([rec, rec])
        self.assertEqual(out[0]["reps"], 2)
        self.assertEqual(out[0]["rerun_rows_loaded_median"], 0)

    def test_lambda_cost_positive(self):
        c = lambda_cost(1000, 512, 1.0)
        self.assertGreater(c["total_usd"], 0)
        self.assertIsNotNone(cost_per_gb(c["total_usd"], 1024 ** 3))

if __name__ == "__main__":
    unittest.main()


class TestSemanticFaultGenerator(unittest.TestCase):
    def test_generator_injects_semantic_faults(self):
        sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
        from generate_data import generate
        d = Path(tempfile.mkdtemp())
        data = d / "gen.csv"; generate(str(data), rows=20000, seed=42)
        s = run_pipeline(str(data), str(d / "db.sqlite"), str(d / "q.csv"))
        self.assertGreater(s.quarantine_by_reason.get("invalid_price", 0), 0)
        self.assertGreater(s.quarantine_by_reason.get("invalid_volume", 0), 0)
        self.assertEqual(sum(s.quarantine_by_reason.values()),
                         s.rows_quarantined)
