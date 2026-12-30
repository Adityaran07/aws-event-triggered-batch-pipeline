# Cost, Latency and Reliability Trade-offs in Event-Triggered Batch Cloud Data Pipelines

Reference implementation and experiment artifacts for the manuscript by
Arpan Wanve (Revor, Nagpur) and Aditya Rangari (IIIT Bhopal).

One pipeline core — row-level validation with quarantine reason codes,
idempotent loading, run audit — executed three ways: local batch,
EC2 batch, and S3-event-triggered AWS Lambda (event-triggered batch
processing, not row-level streaming). Experiments compare runtime,
validation/idempotency overhead, duplicate suppression, failure
recovery, and list-price cost (ap-south-1, dated 28 Dec 2026).

## Layout

- `src/pipeline.py` — validation/quarantine, idempotent load (SQLite;
  no-PK plain-INSERT ablation), run audit, reason-code counts.
- `src/generate_data.py` — seeded synthetic stock-event generator with
  controlled faults: duplicates 1%, nulls 1%, type errors 0.5%,
  non-positive price 0.25%, negative volume 0.25% (seed 42).
- `src/lambda_handler.py` — S3 event adapter (fresh ephemeral DB per
  invocation; stats + quarantine written back to S3).
- `src/batch_runner.py`, `src/mysql_loader.py` — batch entry point and
  RDS MySQL sink (credentials from environment variables only).
- `experiments/run_local.py` — sizes × reps × configs
  (full / no-validation / no-idempotency), one JSON record per run.
- `experiments/analyze.py`, `experiments/stats_tests.py` — median/IQR/
  mean/SD/min/max, bootstrap CI, Mann–Whitney U with Holm correction
  and effect sizes.
- `experiments/failure_recovery.py` — crash mid-load, partial commit,
  redelivery, corrupt file, schema drift.
- `experiments/cost_model.py` — Lambda/EC2 list-price cost model.
- `experiments/results/` — retained raw run logs and summaries behind
  every manuscript number.
- `manuscript/` — LaTeX source, figures, tables, references,
  verification notes.

## Reproduce (local, no AWS account needed)

```bash
python3 -m pip install -r requirements.txt   # only for stats/figures
python3 -m unittest discover tests            # test suite
python3 src/generate_data.py /tmp/data.csv --rows 100000
python3 src/pipeline.py /tmp/data.csv --db /tmp/pipeline.db --quarantine /tmp/q.csv
python3 experiments/run_local.py --sizes 10000,100000,500000 --reps 15 \
    --out experiments/results/local_block2_15rep.jsonl --workdir /tmp/expwork
python3 experiments/analyze.py experiments/results/local_block2_15rep.jsonl
python3 experiments/failure_recovery.py
```

Datasets are regenerated deterministically by the generator (seed 42);
the large CSVs are not committed, only `experiments/data/manifest*.json`
hashes. Verify a regenerated file against the manifest SHA-256.

## Reproduce on AWS (optional, your own account)

Region ap-south-1. Create an S3 bucket, deploy `src/pipeline.py` +
`src/lambda_handler.py` as a Python 3.12 Lambda
(handler `lambda_handler.handler`, `OUTPUT_PREFIX=processed/`),
add an S3 trigger on prefix `raw/` suffix `.csv`, upload generated
CSVs to `raw/`, read `processed/*.stats.json`. EC2 batch: launch a
t3.micro (Amazon Linux 2023) with an S3-read/write IAM role, run
`experiments/run_local.py --mode ec2`, upload results, terminate.
Set a billing budget alert first and delete resources after each block.
See `infra/` for the original smoke-test scripts (adapt bucket/role
names to your account).

## Notes

- Synthetic data only; no production data.
- Lambda sink in the reported block is ephemeral SQLite; durable
  cross-instance idempotency requires a shared store (see manuscript
  limitations).
- AI assistance was used for code and drafting; declared in the
  manuscript.
- Binary files (figure PNG/PDF files and manuscript PDFs) are
  omitted from this GitHub snapshot because the push route is
  text-only; regenerate figures with `manuscript/make_figures.py`
  / `manuscript/make_figures_v6.py` and compile
  `manuscript/main-cluster.tex` for the current manuscript PDF.
  Newest retained logs are in `experiments/results/revision/`
  and `experiments/results/revision2/`.

## License

MIT — see `LICENSE`.
