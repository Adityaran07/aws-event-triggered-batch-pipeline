"""Batch entry point for local/EC2 runs with a config log line.

Usage:
  python3 batch_runner.py data.csv --mode ec2 --instance t3.micro \
      --db pipeline.db --quarantine q.csv --log runs.jsonl
  python3 batch_runner.py data.csv --sink mysql --mode ec2 ...
"""
import argparse, json, platform, sys, time
from dataclasses import asdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from pipeline import run_pipeline

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("input_csv")
    ap.add_argument("--mode", default="local", choices=["local", "ec2"])
    ap.add_argument("--instance", default="", help="EC2 instance type, if any")
    ap.add_argument("--sink", default="sqlite", choices=["sqlite", "mysql"])
    ap.add_argument("--db", default="pipeline.db")
    ap.add_argument("--quarantine", default="quarantine.csv")
    ap.add_argument("--log", default="runs.jsonl")
    ap.add_argument("--no-validation", action="store_true")
    a = ap.parse_args()
    t0 = time.time()
    if a.sink == "mysql":
        from mysql_loader import run_mysql
        stats = run_mysql(a.input_csv, a.quarantine,
                          validate_enabled=not a.no_validation)
    else:
        stats = run_pipeline(a.input_csv, a.db, a.quarantine,
                             validate_enabled=not a.no_validation)
    record = {
        "mode": a.mode, "instance": a.instance, "sink": a.sink,
        "python": platform.python_version(), "platform": platform.platform(),
        "validate_enabled": not a.no_validation,
        "wall_sec": round(time.time() - t0, 4), "stats": asdict(stats),
    }
    with open(a.log, "a", encoding="utf-8") as f:
        f.write(json.dumps(record) + "\n")
    print(json.dumps(record, indent=2))

if __name__ == "__main__":
    main()
