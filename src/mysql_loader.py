"""RDS MySQL loader for the experiment version (optional dependency).

Same validation/quarantine logic as the local core; only the sink
changes. Credentials come from environment variables only, never from
code or the manuscript. Requires: pip install pymysql
"""
import csv, os, time
from pipeline import validate, RunStats, file_hash

SCHEMA = [
    """CREATE TABLE IF NOT EXISTS events(
        event_id VARCHAR(64) PRIMARY KEY, ts VARCHAR(40), symbol VARCHAR(32),
        price DOUBLE, volume BIGINT, source_file VARCHAR(512))""",
    """CREATE TABLE IF NOT EXISTS run_audit(
        run_id BIGINT AUTO_INCREMENT PRIMARY KEY, input_file VARCHAR(512),
        file_hash VARCHAR(64), rows_in BIGINT, rows_loaded BIGINT,
        rows_quarantined BIGINT, duplicates_skipped BIGINT,
        runtime_sec DOUBLE, started_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)""",
]

def connect():
    import pymysql  # optional, installed only where RDS is used
    return pymysql.connect(
        host=os.environ["RDS_HOST"], user=os.environ["RDS_USER"],
        password=os.environ["RDS_PASSWORD"],
        database=os.environ.get("RDS_DB", "pipeline"),
        autocommit=False)

def run_mysql(input_csv, quarantine_csv, validate_enabled=True):
    start = time.time()
    stats = RunStats(input_file=str(input_csv), file_hash=file_hash(input_csv))
    con = connect(); cur = con.cursor()
    for stmt in SCHEMA:
        cur.execute(stmt)
    seen_ids = set()
    with open(input_csv, newline="", encoding="utf-8") as fin, \
         open(quarantine_csv, "w", newline="", encoding="utf-8") as fq:
        reader = csv.DictReader(fin)
        fields = reader.fieldnames or []
        qwriter = csv.DictWriter(fq, fieldnames=fields + ["reason"])
        qwriter.writeheader()
        batch = []
        for row in reader:
            stats.rows_in += 1
            reason = validate(row, seen_ids) if validate_enabled else None
            if reason:
                stats.rows_quarantined += 1
                if reason == "duplicate_event_id":
                    stats.duplicates_skipped += 1
                qwriter.writerow({**{k: row.get(k, "") for k in fields},
                                  "reason": reason})
                continue
            seen_ids.add(row["event_id"])
            batch.append((row["event_id"], row["timestamp"], row["symbol"],
                          float(row["price"]), int(float(row["volume"])),
                          str(input_csv)))
            if len(batch) >= 5000:
                stats.rows_loaded += _flush(cur, batch); batch = []
        if batch:
            stats.rows_loaded += _flush(cur, batch)
    stats.duplicates_skipped += (
        stats.rows_in - stats.rows_quarantined - stats.rows_loaded
        - stats.duplicates_skipped)
    stats.runtime_sec = round(time.time() - start, 4)
    cur.execute(
        "INSERT INTO run_audit(input_file,file_hash,rows_in,rows_loaded,"
        "rows_quarantined,duplicates_skipped,runtime_sec) VALUES (%s,%s,%s,%s,%s,%s,%s)",
        (stats.input_file, stats.file_hash, stats.rows_in, stats.rows_loaded,
         stats.rows_quarantined, stats.duplicates_skipped, stats.runtime_sec))
    con.commit(); con.close()
    return stats

def _flush(cur, batch):
    cur.executemany(
        "INSERT IGNORE INTO events VALUES (%s,%s,%s,%s,%s,%s)", batch)
    return cur.rowcount  # rows actually inserted; rest were duplicates
