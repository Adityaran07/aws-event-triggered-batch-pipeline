"""Summarise results.jsonl: median, IQR and bootstrap CI per group.

Stdlib only. Groups by (mode, config, rows). Headline comparisons in the
manuscript must come from this output, never from a single best run.
"""
import argparse, json, random, statistics
from collections import defaultdict

def quantile(sorted_vals, q):
    if not sorted_vals:
        return None
    pos = (len(sorted_vals) - 1) * q
    lo, hi = int(pos), min(int(pos) + 1, len(sorted_vals) - 1)
    frac = pos - lo
    return sorted_vals[lo] * (1 - frac) + sorted_vals[hi] * frac

def bootstrap_median_ci(vals, iters=2000, seed=42):
    if len(vals) < 2:
        return (vals[0], vals[0]) if vals else (None, None)
    rng = random.Random(seed)
    meds = sorted(statistics.median(rng.choices(vals, k=len(vals)))
                  for _ in range(iters))
    return round(quantile(meds, 0.025), 4), round(quantile(meds, 0.975), 4)

def summarise(records):
    groups = defaultdict(list)
    for r in records:
        groups[(r["mode"], r["config"], r["rows"])].append(r)
    out = []
    for (mode, config, rows), rs in sorted(groups.items()):
        runtimes = sorted(r["first_run"]["runtime_sec"] for r in rs)
        rerun_runtimes = sorted(r["rerun"].get("runtime_sec", 0) for r in rs)
        reasons = {}
        for r in rs:
            for k, v in r["first_run"].get("quarantine_by_reason", {}).items():
                reasons.setdefault(k, []).append(v)
        out.append({
            "mode": mode, "config": config, "rows": rows, "reps": len(rs),
            "runtime_mean_sec": round(statistics.mean(runtimes), 4),
            "runtime_sd_sec": round(statistics.stdev(runtimes), 4) if len(runtimes)>1 else 0.0,
            "runtime_min_sec": runtimes[0], "runtime_max_sec": runtimes[-1],
            "runtime_median_sec": round(statistics.median(runtimes), 4),
            "runtime_iqr_sec": [round(quantile(runtimes, 0.25), 4),
                                round(quantile(runtimes, 0.75), 4)],
            "runtime_median_ci95": bootstrap_median_ci(runtimes),
            "rows_loaded_median": statistics.median(
                r["first_run"]["rows_loaded"] for r in rs),
            "rows_quarantined_median": statistics.median(
                r["first_run"]["rows_quarantined"] for r in rs),
            "rerun_rows_loaded_median": statistics.median(
                r["rerun"]["rows_loaded"] for r in rs),
            "rerun_duplicates_skipped_median": statistics.median(
                r["rerun"]["duplicates_skipped"] for r in rs),
            "rerun_runtime_median_sec": round(
                statistics.median(rerun_runtimes), 4),
            "rerun_runtime_iqr_sec": [round(quantile(rerun_runtimes, 0.25), 4),
                                      round(quantile(rerun_runtimes, 0.75), 4)],
            "rerun_runtime_median_ci95": bootstrap_median_ci(rerun_runtimes),
            "quarantine_by_reason_median": {
                k: statistics.median(v) for k, v in sorted(reasons.items())},
            "table_rows_after_first_median": statistics.median(
                r["first_run"].get("table_rows_after", 0) for r in rs),
            "table_rows_after_rerun_median": statistics.median(
                r["rerun"].get("table_rows_after", 0) for r in rs),
        })
    return out

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("results", nargs="?", default="results.jsonl")
    ap.add_argument("--out", default="summary.json")
    a = ap.parse_args()
    records = [json.loads(line) for line in open(a.results, encoding="utf-8")
               if line.strip()]
    summary = summarise(records)
    with open(a.out, "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)
    for s in summary:
        print(f"{s['mode']:>6} {s['config']:<15} rows={s['rows']:>8} "
              f"median={s['runtime_median_sec']}s "
              f"IQR={s['runtime_iqr_sec']} CI95={s['runtime_median_ci95']} "
              f"rerun_loaded={s['rerun_rows_loaded_median']}")
    print(f"wrote {a.out}")
