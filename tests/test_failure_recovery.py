import json, sys, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "experiments"))
import failure_recovery as fr

class TestFailureRecovery(unittest.TestCase):
    def test_partial_commit_recovery_idempotent_no_duplicates(self):
        db = str(fr.WORK / "test_partial.sqlite"); Path(db).unlink(missing_ok=True)
        fr.crash_load(db, True, 50000, commit_every=10000)
        from pipeline import run_pipeline
        run_pipeline(str(fr.DATA), db, str(fr.WORK / "q_test.csv"), idempotent=True)
        c = fr.counts(db)["events"]
        self.assertEqual(c["duplicate_rows"], 0)
        self.assertEqual(c["distinct_ids"], 96949)
    def test_results_file_consistent(self):
        p = Path(__file__).resolve().parents[1] / "experiments/results/failure_recovery.json"
        if p.exists():
            r = json.loads(p.read_text())
            self.assertEqual(r["scenarios"]["duplicate_redelivery_x3"]["no_pk"]["duplicate_rows_after"], 193898)
if __name__ == "__main__": unittest.main()
