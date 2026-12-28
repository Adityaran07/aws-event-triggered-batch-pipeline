# Cost scenarios (ap-south-1 list prices, accessed 28 Dec 2026)

Prices: `manuscript/aws-prices-2026-12-28.md`. **All figures are
compute/request/storage list-price estimates, not complete deployment
cost**: excluded are data transfer out, CloudWatch logs, CPU-credit
charges beyond baseline (T3 Unlimited $0.05/vCPU-hour if burst sustained),
operational labour, tax/GST, and free-tier credits. Lambda billed duration
uses median pipeline runtime + 1.65 s overhead from one smoke test
(assumption, sensitivity in manuscript; replace with CloudWatch REPORT
distribution when available).

## EC2 t3.micro scenarios ($0.0112/h, per-second, 60 s minimum)
| Scenario | Compute/month | + EBS gp3 8 GB ($0.7296/mo) |
|---|---|---|
| Always-on 730 h | $8.176 | $8.906 |
| Scheduled 1 h/day (30 h) | $0.336 | $1.066 (EBS billed while stopped) |
| Self-terminating per run | $0.000187/run at 60 s minimum; $0.000202/run assuming 60 s boot + 5 s processing (65 s billed); $0.000333/run at 90 s boot + 17 s | EBS only while volume exists; terminated instance with delete-on-termination volume: negligible, state assumption |

Boot overhead is an assumption (not measured; EC2 experiment block boot-to-
results was ~3 min including downloads/experiment matrix, not a single
file). Scheduled 1 h/day can process ~749 files of 500k rows/hour at the
measured 4.81 s EC2 median, so capacity is not binding at small-team volumes;
the binding constraint is freshness latency (up to 24 h wait) vs Lambda
event-triggered processing. This is event-triggered batch file ingestion,
not continuous streaming.

## Lambda per run (512 MB) incl. S3 requests/storage
S3 per file: 3 PUT (raw, quarantine, stats) + 1 GET = $0.0000154.
Storage: input retained 1 month at $0.025/GB-month.
| Rows | Lambda compute | +S3 requests | +1 mo storage | Total first month |
|---|---|---|---|---|
| 10k | $0.0000165 | $0.0000154 | $0.0000122 | $0.0000441 |
| 100k | $0.0000414 | $0.0000154 | $0.0001172 | $0.0001740 |
| 500k | $0.0001530 | $0.0000154 | $0.0005884 | $0.0007568 |

S3 requests/storage are the same order as Lambda compute at these sizes and
must not be silently excluded; storage dominates if files are retained.

## Break-even runs/month (Lambda compute only vs EC2 scenario)
| Rows | vs always-on $8.176 | vs always-on+EBS $8.906 | vs scheduled 1 h/day compute $0.336 |
|---|---|---|---|
| 10k | 494,440 | 538,563 | 20,319 |
| 100k | 197,345 | 214,955 | 8,110 |
| 500k | 53,421 | 58,188 | 2,195 |

Honest read: against a scheduled/self-terminating EC2 (the operational
model actually used in the experiments), Lambda's cost advantage narrows
sharply and per-run self-terminating EC2 ($0.00019-0.00033) is comparable
to Lambda at 500k ($0.000153 compute). Lambda's defensible advantage is
zero idle cost + event-triggered freshness without scheduling/boot
management, not an unconditional cost win. Always-on break-evens must be
labelled compute-only under the always-on assumption.

## Bibliography entry to add
Amazon Web Services. Amazon EC2 On-Demand Instance Pricing. Accessed
28 Dec 2026. https://aws.amazon.com/ec2/pricing/on-demand/ (t3.micro Linux
ap-south-1 $0.0112/hour, per-second billing 60 s minimum; T3 Unlimited CPU
credits $0.05/vCPU-hour). Also cite Lambda pricing
https://aws.amazon.com/lambda/pricing, S3 https://aws.amazon.com/s3/pricing/,
EBS https://aws.amazon.com/ebs/pricing with access date and region.
