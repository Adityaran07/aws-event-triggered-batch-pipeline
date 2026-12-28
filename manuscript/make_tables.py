import json, numpy as np
R='/home/hatch/workspace/projects/aws-pipeline-journal/repo'; res=f'{R}/experiments/results'
local=json.load(open(f'{res}/local_block1_summary.json')); ec2=json.load(open(f'{res}/ec2_summary.json'))
lam=json.load(open(f'{res}/lambda_block2_all.json')); lam1=json.load(open(f'{res}/lambda_block1_all.json'))
sizes=[10000,100000,500000]
def get(d,c,s): return next(x for x in d if x['config']==c and x['rows']==s)
def ls(data,s):
 t=sorted(r['runtime_sec'] for r in data if r['rows_in']==s); return np.percentile(t,[25,50,75],method='linear'),t
def fmt(x): return f"{x:,.4f}".rstrip('0').rstrip('.') if x<10 else f"{x:,.2f}"
L=[]
L.append("# Manuscript tables — AWS pipeline paper (Computing, Springer)\n")
L.append("Generated 28 Dec 2026 from raw result files. Every number traces to the files named in Calculation notes. n=5 repetitions per cell unless stated. Runtime = pipeline runtime_sec (first/clean run), not wall time including data generation/rerun.\n")
L.append("## Table 1. Main runtime comparison, full pipeline (median [IQR], seconds)\n")
L.append("| Input rows | Input size (MB) | Local | EC2 t3.micro | Lambda 512 MB | Lambda/EC2 ratio |")
L.append("|---:|---:|---:|---:|---:|---:|")
bytes_in={10000:504695,100000:5046733,500000:25234244}
for s in sizes:
 lo=get(local,'full',s); ec=get(ec2,'full',s); q,_=ls(lam,s)
 L.append(f"| {s:,} | {bytes_in[s]/1e6:.2f} | {lo['runtime_median_sec']:.4f} [{lo['runtime_iqr_sec'][0]:.4f}, {lo['runtime_iqr_sec'][1]:.4f}] | {ec['runtime_median_sec']:.4f} [{ec['runtime_iqr_sec'][0]:.4f}, {ec['runtime_iqr_sec'][1]:.4f}] | {q[1]:.4f} [{q[0]:.4f}, {q[2]:.4f}] | {q[1]/ec['runtime_median_sec']:.2f}x |")
L.append("\nSources: local_block1_summary.json (full), ec2_summary.json (full; mode field reads 'local' because same runner code executed on EC2), lambda_block2_all.json (clean-load rerun; IQR computed here by linear-interpolation percentiles from the 5 raw runtimes). Input bytes from input_bytes in local_block1.jsonl/ec2_results.jsonl. Ratio = Lambda median / EC2 median.\n")
L.append("## Table 2. Ablation: validation and idempotency overhead (median runtime, seconds)\n")
L.append("| Mode | Rows | Full | No validation | Validation overhead | No idempotency | Idempotency overhead |")
L.append("|---|---:|---:|---:|---:|---:|---:|")
for name,data in [('Local',local),('EC2 t3.micro',ec2)]:
 for s in sizes:
  f=get(data,'full',s)['runtime_median_sec']; nv=get(data,'no_validation',s)['runtime_median_sec']; ni=get(data,'no_idempotency',s)['runtime_median_sec']
  L.append(f"| {name} | {s:,} | {f:.4f} | {nv:.4f} | {(f/nv-1)*100:+.1f}% | {ni:.4f} | {(f/ni-1)*100:+.1f}% |")
L.append("\nOverhead = (full/ablated - 1) x 100, from medians in local_block1_summary.json and ec2_summary.json. Note local 10k no-validation IQR is wide ([0.2141, 0.3261]) so its +45.5% overhead estimate is unstable; EC2 estimates are tighter.\n")
L.append("## Table 3. Quarantine and idempotency outcomes (identical every repetition)\n")
L.append("| Rows in | Loaded (full) | Quarantined (full) | Quarantine rate | In-file duplicates skipped | Rerun loaded (idempotent) | Rerun loaded (no idempotency) | Loaded (no validation) | Quarantined (no validation) |")
L.append("|---:|---:|---:|---:|---:|---:|---:|---:|---:|")
for s in sizes:
 f=get(local,'full',s); ni=get(local,'no_idempotency',s); nv=get(local,'no_validation',s)
 L.append(f"| {s:,} | {f['rows_loaded_median']:,} | {f['rows_quarantined_median']:,} | {f['rows_quarantined_median']/s*100:.2f}% | {ni['rerun_duplicates_skipped_median']:,} | {f['rerun_rows_loaded_median']:,} | {ni['rerun_rows_loaded_median']:,} | {nv['rows_loaded_median']:,} | {nv['rows_quarantined_median']:,} |")
L.append("\nCounts identical in local, EC2 and Lambda clean-load runs (verified: loaded 9,735/97,467/487,469 and quarantined 265/2,533/12,531 in every lambda_block2 rep). In-file duplicates = duplicates_skipped on first run (from no-idempotency rerun_duplicates_skipped_median, equal to first-run value). No-validation still quarantines unloadable rows (load_type_error), hence non-zero quarantine; extra loaded rows vs full are invalid rows that validation would have caught (e.g. 100k: 97,806 vs 97,467, i.e. 339 bad rows admitted).\n")
L.append("### Duplicate-path observation (Lambda block 1, label separately — do not pool with Table 1)\n")
L.append("Warm-container /tmp database persistence made reps 2-5 load 0 new rows (all duplicates skipped: 9,845 / 98,474 / 492,486) with median runtimes 0.2803 / 2.9652 / 15.9405 s (lambda_block1_all.json). This is evidence of idempotent duplicate suppression on AWS, not clean-load timing.\n")
# Costs
L.append("## Table 4. Cost model (ap-south-1 list prices, 28 Dec 2026; USD, before tax, free tier excluded)\n")
L.append("**Billed-duration assumption (stated):** billed seconds = median pipeline runtime + 1.65 s fixed overhead, from the single smoke-test observation (pipeline runtime 3.3227 s, billed duration 4.97 s, difference 1.6473 s; aws_smoke_2026-12-28.stats.json + Lambda Monitor). This is an assumption, not a measured per-run billed duration; sensitivity: using runtime alone lowers cost/run by 84%/33%/10% at 10k/100k/500k.\n")
L.append("| Rows/run | Lambda median runtime (s) | Assumed billed (s) | Lambda cost/run (USD) | Cost per GB input (USD) | Break-even vs always-on EC2 (runs/month) |")
L.append("|---:|---:|---:|---:|---:|---:|")
for s in sizes:
 med=ls(lam,s)[0][1]; billed=med+1.65; c=0.5*billed*0.0000166667+0.20/1e6
 L.append(f"| {s:,} | {med:.4f} | {billed:.4f} | {c:.6f} | {c/(bytes_in[s]/1e9):.4f} | {8.176/c:,.0f} |")
L.append("""
EC2 t3.micro always-on: $0.0112/hour x 730 h/month = **$8.176/month** (instance only; EBS gp3, S3 storage/requests, data transfer and T3 Unlimited CPU credits excluded — see aws-prices-2026-12-28.md).
Lambda cost/run = 0.5 GB x billed s x $0.0000166667/GB-s + $0.20/1M requests. Cost/GB uses decimal GB of input CSV. Break-even = 8.176 / cost-per-run.
Interpretation: below ~53k runs/month at 500k rows (or ~197k at 100k, ~494k at 10k), Lambda compute is cheaper than keeping one t3.micro always on; above that, always-on EC2 compute is cheaper, before counting EC2 idle-capacity, EBS, and operational costs. Lambda always-free tier (1M requests + 400,000 GB-s/month) would make small-team usage effectively $0 and is excluded here for a like-for-like list-price comparison.
""")
L.append("## Figure captions (draft)\n")
L.append("- Fig. 1 (figures/fig1_runtime_comparison): Median full-pipeline runtime by execution mode and input size (n=5, whiskers IQR, log scale). Lambda at 512 MB is 2.8x/3.1x/3.5x slower than EC2 t3.micro at 10k/100k/500k rows (ratios from Table 1 medians: 0.3103/0.1108, 3.2976/1.0568, 16.6919/4.8069).")
L.append("- Fig. 2 (figures/fig2_validation_overhead): Validation overhead, full vs no-validation medians, local and EC2.")
L.append("- Fig. 3 (figures/fig3_cost_breakeven): Monthly Lambda compute cost vs runs/month against always-on EC2 t3.micro ($8.18/month); dots mark break-even runs/month from Table 4.")
open(f'{R}/manuscript/tables.md','w').write("\n".join(L)+"\n")
print("written")
