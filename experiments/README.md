# Experiments
Matrix and metrics are defined in AWS-Pipeline-Journal-Upgrade-Plan-v2.
Raw results CSVs go here, one file per experiment block, never edited by hand.

## Local experiment code (added 27 Dec 2026)
- `run_local.py` — sizes x reps x ablations (full / no_validation / no_idempotency), one JSON record per run including rerun duplicate behaviour.
- `analyze.py` — median, IQR, bootstrap 95% CI per group; manuscript numbers come from here, never a single best run.
- `cost_model.py` — cost from published pricing inputs; PRICES must be filled with dated ap-south-1 prices before use.
- `src/batch_runner.py` — local/EC2 entry point with config log (sqlite or mysql sink).
- `src/mysql_loader.py` — RDS MySQL sink, credentials from env vars only, needs pymysql.
- Fault-injection tests in `tests/test_experiments.py` (schema drift, partial file, duplicate rerun, ablations). 11 tests passing.
- Sanity run (NOT a paper result): 10k/100k rows, 3 reps, in `experiments/results/local_sanity*`. Validation overhead about 23% at 100k rows locally; idempotent rerun loaded 0 vs 97,467 reloads without idempotency.
