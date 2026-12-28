# Local block 2, 15 repetitions: descriptive stats and tests (28 Dec 2026)

Raw: `experiments/results/local_block2_15rep.jsonl` (135 records); summary `local_block2_15rep_summary.json`; tests `local_block2_15rep_stats.json` via `experiments/stats_tests.py` (scipy Mann-Whitney U, two-sided). Shared-VM noise visible in wide IQRs, esp. 10k.

| Config | Rows | Mean | SD | Median | IQR | Min | Max | Median 95% CI (bootstrap) |
|---|---|---|---|---|---|---|---|---|
| full | 10000 | 0.3407 | 0.0646 | 0.3339 | [0.281, 0.3957] | 0.2683 | 0.4453 | [0.2843, 0.3983] |
| full | 100000 | 1.3247 | 0.1359 | 1.2687 | [1.2243, 1.4217] | 1.161 | 1.6007 | [1.2306, 1.4484] |
| full | 500000 | 5.1007 | 0.281 | 4.9676 | [4.8957, 5.3621] | 4.7342 | 5.6044 | [4.9086, 5.4305] |
| no_idempotency | 10000 | 0.3673 | 0.1033 | 0.3164 | [0.2743, 0.4685] | 0.2613 | 0.5646 | [0.2782, 0.4693] |
| no_idempotency | 100000 | 1.1836 | 0.0852 | 1.1788 | [1.157, 1.206] | 1.0291 | 1.3907 | [1.1622, 1.2119] |
| no_idempotency | 500000 | 5.4182 | 2.568 | 4.6873 | [4.4941, 4.9009] | 4.2272 | 14.5432 | [4.5463, 4.9155] |
| no_validation | 10000 | 0.3465 | 0.053 | 0.3534 | [0.3175, 0.3899] | 0.2612 | 0.4123 | [0.3323, 0.4037] |
| no_validation | 100000 | 1.1055 | 0.1198 | 1.1075 | [1.037, 1.1346] | 0.9314 | 1.3666 | [1.0759, 1.139] |
| no_validation | 500000 | 4.5212 | 0.928 | 4.1997 | [4.0171, 4.48] | 3.7412 | 6.8953 | [4.0434, 4.6143] |

## Mann-Whitney U (first-run runtime, full vs ablation), Holm across 6 tests

Cliff's delta > 0 means full tends to be slower; |delta| ~0.33 medium, >0.474 large (conventional thresholds). Rank-biserial r reported with scipy U convention (sign opposite Cliff's delta here).

| Rows | Comparison | U | p raw | p Holm | Cliff's delta | rank-biserial r |
|---|---|---|---|---|---|---|
| 10000 | full vs no_validation | 111 | 0.9669 | 1 | -0.013 | 0.013 |
| 10000 | full vs no_idempotency | 105 | 0.7716 | 1 | -0.067 | 0.067 |
| 100000 | full vs no_validation | 206 | 0.0001146 | 0.0006874 | 0.831 | -0.831 |
| 100000 | full vs no_idempotency | 183 | 0.003691 | 0.01476 | 0.627 | -0.627 |
| 500000 | full vs no_validation | 192 | 0.00105 | 0.00525 | 0.707 | -0.707 |
| 500000 | full vs no_idempotency | 173 | 0.01282 | 0.03847 | 0.538 | -0.538 |

Interpretation: at 100k/500k, full is significantly slower than both ablations after Holm correction, with large effect sizes (delta 0.54-0.83). At 10k, no significant difference and near-zero effect: fixed overhead/noise dominates, so no 10k overhead percentage should be quoted. Validation overhead (median ratio): 100k +14.6%, 500k +18.3% in this 15-rep block (vs +30.8%/+33.0% in 5-rep block; report both or use 15-rep as primary and note VM noise). Idempotency first-run cost (median ratio): 100k +7.6%, 500k +6.0%.

## Why not Wilcoxon signed-rank
Rep index is not a pairing unit: every rep uses the identical seed-42 dataset per size and reps are sequential runs on a shared VM, so rep i of one config shares no dataset draw or controlled condition with rep i of another; pairing by index would be arbitrary. Mann-Whitney U (independent samples) is therefore the correct choice. Wilcoxon would become appropriate only under a redesigned protocol where each rep draws a fresh dataset seed and all configs run on that same draw (paired by seed), ideally with randomised config order to control drift. That redesign is noted as future strengthening, not claimed here.
