"""Local experiment runner: sizes x repetitions x ablations.

Writes one JSON line per run to results.jsonl with full config so every
manuscript number traces to a raw run record. Local timings are a
baseline only; they are never reported as AWS results.
"""
import argparse, json, os, platform, sqlite3, sys, tempfile, time
from dataclasses import asdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from generate_data import generate
from pipeline import run_pipeline

CONFIGS = [
    {"name": "full", "validate_enabled": True, "idempotent": True},
    {"name": "no_validation", "validate_enabled": False, "idempotent": True},
    {"name": "no_idempotency", "validate_enabled": True, "idempotent": False},
]

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sizes", default="10000,100000,1000000",
                    help="comma-separated row counts")
    ap.add_argument("--reps", type=int, default=5)
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--out", default="results.jsonl")
    ap.add_argument("--workdir", default=None)
    ap.add_argument("--mode", default="local",
                    help="label recorded in each run record (local/ec2)")
    a = ap.parse_args()
    work = Path(a.workdir or tempfile.mkdtemp(prefix="pipeline-exp-"))
    work.mkdir(parents=True, exist_ok=True)
    records = []
    for rows in [int(s) for s in a.sizes.split(",") if s.strip()]:
        data = work / f"data_{rows}.csv"
        if not data.exists():
            generate(str(data), rows, seed=a.seed)
        size_bytes = data.stat().st_size
        for cfg in CONFIGS:
            for rep in range(1, a.reps + 1):
                db = work / f"db_{rows}_{cfg['name']}_{rep}.sqlite"
                q = work / f"q_{rows}_{cfg['name']}_{rep}.csv"
                for p in (db, q):
                    if p.exists():
                        p.unlink()
                t0 = time.time()
                stats = run_pipeline(str(data), str(db), str(q),
                                     validate_enabled=cfg["validate_enabled"],
                                     idempotent=cfg["idempotent"])
                # second pass on same DB measures duplicate-event behaviour
                stats2 = run_pipeline(str(data), str(db), str(q) + ".rerun",
                                      validate_enabled=cfg["validate_enabled"],
                                      idempotent=cfg["idempotent"])
                con = sqlite3.connect(db)
                table_counts = {t: con.execute(
                    f"SELECT COUNT(*) FROM {t}").fetchone()[0]
                    for t in ("events", "events_nopk")}
                con.close()
                rec = {
                    "mode": a.mode, "config": cfg["name"], "rows": rows,
                    "python_version": platform.python_version(),
                    "platform": platform.platform(),
                    "table_rows_after_rerun": table_counts,
                    "input_bytes": size_bytes, "rep": rep, "seed": a.seed,
                    "validate_enabled": cfg["validate_enabled"],
                    "idempotent": cfg["idempotent"],
                    "wall_sec": round(time.time() - t0, 4),
                    "first_run": asdict(stats), "rerun": asdict(stats2),
                    "throughput_rows_per_sec": round(rows / stats.runtime_sec, 1)
                    if stats.runtime_sec else None,
                }
                records.append(rec)
                print(json.dumps({k: rec[k] for k in
                      ("config", "rows", "rep", "wall_sec")}))
    with open(a.out, "w", encoding="utf-8") as f:
        for r in records:
            f.write(json.dumps(r) + "\n")
    print(f"wrote {len(records)} run records to {a.out}")

if __name__ == "__main__":
    main()
