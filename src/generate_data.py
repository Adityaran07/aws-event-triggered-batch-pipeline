"""Seeded synthetic dataset generator with controlled fault injection.

Fault rates (v2, 28 Dec 2026 reviewer revision): duplicate event rows
1%, missing field (symbol/price/volume) 1%, unparseable price 0.5%,
non-positive price 0.25%, negative volume 0.25%. The semantic faults
(invalid price/volume) parse cleanly, so only validation can catch
them; v1 never injected them, leaving those rules untested.
"""
import argparse, csv, random
from datetime import datetime, timedelta

SYMBOLS = ["RELIANCE", "TCS", "INFY", "HDFCBANK", "SBIN", "ITC", "LT", "AXISBANK"]

def generate(path, rows, seed=42, null_rate=0.01, dup_rate=0.01, type_error_rate=0.005,
             invalid_price_rate=0.0025, invalid_volume_rate=0.0025):
    rng = random.Random(seed)
    base = datetime(2026, 1, 1, 9, 15)
    written = []
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f); w.writerow(["event_id", "timestamp", "symbol", "price", "volume"])
        for i in range(rows):
            if written and rng.random() < dup_rate:
                w.writerow(rng.choice(written)); continue
            row = [f"E{i:08d}", (base + timedelta(seconds=i)).isoformat(),
                   rng.choice(SYMBOLS), round(rng.uniform(50, 3500), 2), rng.randint(1, 100000)]
            r = rng.random()
            if r < null_rate:
                row[rng.randrange(2, 5)] = ""
            elif r < null_rate + type_error_rate:
                row[3] = "not_a_price"
            elif r < null_rate + type_error_rate + invalid_price_rate:
                row[3] = rng.choice([0, -round(rng.uniform(1, 500), 2)])
            elif r < (null_rate + type_error_rate + invalid_price_rate
                      + invalid_volume_rate):
                row[4] = -rng.randint(1, 100000)
            written.append(row); w.writerow(row)

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("path"); ap.add_argument("--rows", type=int, default=100000)
    ap.add_argument("--seed", type=int, default=42)
    a = ap.parse_args(); generate(a.path, a.rows, a.seed)
    print(f"wrote {a.rows} rows to {a.path}")
