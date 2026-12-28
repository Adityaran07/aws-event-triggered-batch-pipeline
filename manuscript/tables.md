# Manuscript tables — AWS pipeline paper (Computing, Springer)

Generated 28 Dec 2026 from raw result files. Every number traces to the files named in Calculation notes. n=5 repetitions per cell unless stated. Runtime = pipeline runtime_sec (first/clean run), not wall time including data generation/rerun.

## Table 1. Main runtime comparison, full pipeline (median [IQR], seconds)

| Input rows | Input size (MB) | Local | EC2 t3.micro | Lambda 512 MB | Lambda/EC2 ratio |
|---:|---:|---:|---:|---:|---:|
| 10,000 | 0.50 | 0.3149 [0.3147, 0.3218] | 0.1108 [0.1107, 0.1120] | 0.3103 [0.3085, 0.3122] | 2.80x |
| 100,000 | 5.05 | 1.1212 [1.1057, 1.1604] | 1.0568 [1.0064, 1.0596] | 3.2976 [3.2785, 3.3275] | 3.12x |
| 500,000 | 25.23 | 4.7719 [4.7445, 4.9816] | 4.8069 [4.8062, 4.8445] | 16.6919 [16.6424, 16.7287] | 3.47x |

Sources: local_block1_summary.json (full), ec2_summary.json (full; mode field reads 'local' because same runner code executed on EC2), lambda_block2_all.json (clean-load rerun; IQR computed here by linear-interpolation percentiles from the 5 raw runtimes). Input bytes from input_bytes in local_block1.jsonl/ec2_results.jsonl. Ratio = Lambda median / EC2 median.

## Table 2. Ablation: validation and idempotency overhead (median runtime, seconds)

| Mode | Rows | Full | No validation | Validation overhead | No idempotency | Idempotency overhead |
|---|---:|---:|---:|---:|---:|---:|
| Local | 10,000 | 0.3149 | 0.2165 | +45.5% | 0.3040 | +3.6% |
| Local | 100,000 | 1.1212 | 0.8979 | +24.9% | 1.1254 | -0.4% |
| Local | 500,000 | 4.7719 | 3.9490 | +20.8% | 4.7464 | +0.5% |
| EC2 t3.micro | 10,000 | 0.1108 | 0.0892 | +24.2% | 0.1101 | +0.6% |
| EC2 t3.micro | 100,000 | 1.0568 | 0.7523 | +40.5% | 0.9592 | +10.2% |
| EC2 t3.micro | 500,000 | 4.8069 | 3.8166 | +25.9% | 4.8317 | -0.5% |

Overhead = (full/ablated - 1) x 100, from medians in local_block1_summary.json and ec2_summary.json. Note local 10k no-validation IQR is wide ([0.2141, 0.3261]) so its +45.5% overhead estimate is unstable; EC2 estimates are tighter.

## Table 3. Quarantine and idempotency outcomes (identical every repetition)

| Rows in | Loaded (full) | Quarantined (full) | Quarantine rate | In-file duplicates skipped | Rerun loaded (idempotent) | Rerun loaded (no idempotency) | Loaded (no validation) | Quarantined (no validation) |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 10,000 | 9,735 | 265 | 2.65% | 110 | 0 | 9,735 | 9,768 | 120 |
| 100,000 | 97,467 | 2,533 | 2.53% | 1,007 | 0 | 97,467 | 97,806 | 1,182 |
| 500,000 | 487,469 | 12,531 | 2.51% | 5,017 | 0 | 487,469 | 489,179 | 5,786 |

Counts identical in local, EC2 and Lambda clean-load runs (verified: loaded 9,735/97,467/487,469 and quarantined 265/2,533/12,531 in every lambda_block2 rep). In-file duplicates = duplicates_skipped on first run (from no-idempotency rerun_duplicates_skipped_median, equal to first-run value). No-validation still quarantines unloadable rows (load_type_error), hence non-zero quarantine; extra loaded rows vs full are invalid rows that validation would have caught (e.g. 100k: 97,806 vs 97,467, i.e. 339 bad rows admitted).

### Duplicate-path observation (Lambda block 1, label separately — do not pool with Table 1)

Warm-container /tmp database persistence made reps 2-5 load 0 new rows (all duplicates skipped: 9,845 / 98,474 / 492,486) with median runtimes 0.2803 / 2.9652 / 15.9405 s (lambda_block1_all.json). This is evidence of idempotent duplicate suppression on AWS, not clean-load timing.

## Table 4. Cost model (ap-south-1 list prices, 28 Dec 2026; USD, before tax, free tier excluded)

**Billed-duration assumption (stated):** billed seconds = median pipeline runtime + 1.65 s fixed overhead, from the single smoke-test observation (pipeline runtime 3.3227 s, billed duration 4.97 s, difference 1.6473 s; aws_smoke_2026-12-28.stats.json + Lambda Monitor). This is an assumption, not a measured per-run billed duration; sensitivity: using runtime alone lowers cost/run by 84%/33%/10% at 10k/100k/500k.

| Rows/run | Lambda median runtime (s) | Assumed billed (s) | Lambda cost/run (USD) | Cost per GB input (USD) | Break-even vs always-on EC2 (runs/month) |
|---:|---:|---:|---:|---:|---:|
| 10,000 | 0.3103 | 1.9603 | 0.000017 | 0.0328 | 494,440 |
| 100,000 | 3.2976 | 4.9476 | 0.000041 | 0.0082 | 197,345 |
| 500,000 | 16.6919 | 18.3419 | 0.000153 | 0.0061 | 53,421 |

EC2 t3.micro always-on: $0.0112/hour x 730 h/month = **$8.176/month** (instance only; EBS gp3, S3 storage/requests, data transfer and T3 Unlimited CPU credits excluded — see aws-prices-2026-12-28.md).
Lambda cost/run = 0.5 GB x billed s x $0.0000166667/GB-s + $0.20/1M requests. Cost/GB uses decimal GB of input CSV. Break-even = 8.176 / cost-per-run.
Interpretation: below ~53k runs/month at 500k rows (or ~197k at 100k, ~494k at 10k), Lambda compute is cheaper than keeping one t3.micro always on; above that, always-on EC2 compute is cheaper, before counting EC2 idle-capacity, EBS, and operational costs. Lambda always-free tier (1M requests + 400,000 GB-s/month) would make small-team usage effectively $0 and is excluded here for a like-for-like list-price comparison.

## Figure captions (draft)

- Fig. 1 (figures/fig1_runtime_comparison): Median full-pipeline runtime by execution mode and input size (n=5, whiskers IQR, log scale). Lambda at 512 MB is 2.8x/3.1x/3.5x slower than EC2 t3.micro at 10k/100k/500k rows (ratios from Table 1 medians: 0.3103/0.1108, 3.2976/1.0568, 16.6919/4.8069).
- Fig. 2 (figures/fig2_validation_overhead): Validation overhead, full vs no-validation medians, local and EC2.
- Fig. 3 (figures/fig3_cost_breakeven): Monthly Lambda compute cost vs runs/month against always-on EC2 t3.micro ($8.18/month); dots mark break-even runs/month from Table 4.
