"""Data-quality-aware, idempotent CSV pipeline (local core).

The same transformation core is intended to run in three modes:
local batch, EC2 batch and Lambda event-driven. Storage and database
access are isolated so the AWS adapters can replace the local ones
without changing validation or loading logic.
"""
import csv, hashlib, json, sqlite3, time
from dataclasses import dataclass, asdict, field
from pathlib import Path

REQUIRED = ["event_id", "timestamp", "symbol", "price", "volume"]

@dataclass
class RunStats:
    input_file: str
    rows_in: int = 0
    rows_loaded: int = 0
    rows_quarantined: int = 0
    duplicates_skipped: int = 0
    quarantine_by_reason: dict = field(default_factory=dict)
    table_rows_after: int = 0
    runtime_sec: float = 0.0
    file_hash: str = ""

def file_hash(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()

def validate(row, seen_ids):
    """Return a quarantine reason code, or None if the row is clean."""
    for col in REQUIRED:
        if col not in row or row[col] is None or str(row[col]).strip() == "":
            return f"missing_{col}"
    if row["event_id"] in seen_ids:
        return "duplicate_event_id"
    try:
        price = float(row["price"]); volume = int(float(row["volume"]))
    except (TypeError, ValueError):
        return "type_error"
    if price <= 0:
        return "invalid_price"
    if volume < 0 or volume > 10**9:
        return "invalid_volume"
    if len(str(row["symbol"]).strip()) > 16:
        return "symbol_too_long"
    return None

def init_db(db_path):
    con = sqlite3.connect(db_path)
    con.execute("""CREATE TABLE IF NOT EXISTS events(
        event_id TEXT PRIMARY KEY, timestamp TEXT, symbol TEXT,
        price REAL, volume INTEGER, source_file TEXT)""")
    # No primary key / unique index: the no-idempotency ablation target.
    # Plain INSERT here truly duplicates rows on re-run (INSERT OR REPLACE
    # on a PK table only rewrites them, which cannot measure duplication).
    con.execute("""CREATE TABLE IF NOT EXISTS events_nopk(
        event_id TEXT, timestamp TEXT, symbol TEXT,
        price REAL, volume INTEGER, source_file TEXT)""")
    con.execute("""CREATE TABLE IF NOT EXISTS run_audit(
        run_id INTEGER PRIMARY KEY AUTOINCREMENT, input_file TEXT,
        file_hash TEXT, rows_in INTEGER, rows_loaded INTEGER,
        rows_quarantined INTEGER, duplicates_skipped INTEGER,
        runtime_sec REAL, started_at TEXT)""")
    con.commit(); return con

def run_pipeline(input_csv, db_path, quarantine_csv, validate_enabled=True, idempotent=True):
    start = time.time()
    stats = RunStats(input_file=str(input_csv), file_hash=file_hash(input_csv))
    con = init_db(db_path)
    seen_ids = set()
    def quarantine(reason):
        stats.rows_quarantined += 1
        stats.quarantine_by_reason[reason] = \
            stats.quarantine_by_reason.get(reason, 0) + 1
    qpath = Path(quarantine_csv); qpath.parent.mkdir(parents=True, exist_ok=True)
    with open(input_csv, newline="", encoding="utf-8") as fin, \
         open(qpath, "w", newline="", encoding="utf-8") as fq:
        reader = csv.DictReader(fin)
        qwriter = csv.DictWriter(fq, fieldnames=(reader.fieldnames or REQUIRED) + ["reason"])
        qwriter.writeheader()
        for row in reader:
            stats.rows_in += 1
            reason = validate(row, seen_ids) if validate_enabled else None
            if reason:
                quarantine(reason)
                if reason == "duplicate_event_id":
                    stats.duplicates_skipped += 1
                qwriter.writerow({**{k: row.get(k, "") for k in (reader.fieldnames or REQUIRED)},
                                  "reason": reason})
                continue
            seen_ids.add(row["event_id"])
            try:
                price = float(row["price"]); volume = int(float(row["volume"]))
            except (TypeError, ValueError):
                quarantine("load_type_error")
                qwriter.writerow({**{k: row.get(k, "") for k in (reader.fieldnames or REQUIRED)},
                                  "reason": "load_type_error"})
                continue
            # Idempotent: PK + INSERT OR IGNORE. Ablation: plain INSERT
            # into events_nopk (no PK/unique index), so a re-run appends
            # a second copy of every loaded row.
            stmt = ("INSERT OR IGNORE INTO events VALUES (?,?,?,?,?,?)"
                    if idempotent else
                    "INSERT INTO events_nopk VALUES (?,?,?,?,?,?)")
            cur = con.execute(stmt,
                (row["event_id"], row["timestamp"], row["symbol"],
                 price, volume, str(input_csv)))
            if cur.rowcount == 1:
                stats.rows_loaded += 1
            else:  # already loaded by an earlier run: idempotent re-run
                stats.duplicates_skipped += 1
        con.commit()
    table = "events" if idempotent else "events_nopk"
    stats.table_rows_after = con.execute(
        f"SELECT COUNT(*) FROM {table}").fetchone()[0]
    stats.runtime_sec = round(time.time() - start, 4)
    con.execute("INSERT INTO run_audit(input_file,file_hash,rows_in,rows_loaded,"
                "rows_quarantined,duplicates_skipped,runtime_sec,started_at) "
                "VALUES (?,?,?,?,?,?,?,datetime('now'))",
                (stats.input_file, stats.file_hash, stats.rows_in, stats.rows_loaded,
                 stats.rows_quarantined, stats.duplicates_skipped, stats.runtime_sec))
    con.commit(); con.close()
    return stats

if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("input_csv"); ap.add_argument("--db", default="pipeline.db")
    ap.add_argument("--quarantine", default="quarantine.csv")
    a = ap.parse_args()
    print(json.dumps(asdict(run_pipeline(a.input_csv, a.db, a.quarantine)), indent=2))
