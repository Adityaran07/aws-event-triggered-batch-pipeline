import json, random, statistics as st, math
from pathlib import Path
base=Path.home()/"workspace/projects/aws-pipeline-journal/repo/experiments/results"
def load(fn):
    d={}
    for line in open(base/fn):
        r=json.loads(line); d.setdefault((r['mode'],r['config'],r['rows']),[]).append(r['first_run']['runtime_sec'])
    return d
D={**load('local_block2_15rep.jsonl'),**load('ec2_v2_results.jsonl')}
rng=random.Random(42)
def boot_diff_ratio(a,b,n=20000):
    diffs=[];ratios=[]
    for _ in range(n):
        ma=st.median(rng.choices(a,k=len(a))); mb=st.median(rng.choices(b,k=len(b)))
        diffs.append(ma-mb); ratios.append(ma/mb)
    diffs.sort();ratios.sort()
    q=lambda x,p:x[int(p*(len(x)-1))]
    return (q(diffs,.025),q(diffs,.975)),(q(ratios,.025),q(ratios,.975))
for mode in ['local','ec2']:
 for rows in [100000,500000]:
  for cfg in ['no_validation','no_idempotency']:
    a=D[(mode,'full',rows)];b=D[(mode,cfg,rows)]
    ci,ratio=boot_diff_ratio(a,b)
    print(mode,rows,cfg,f"med {st.median(a):.3f} vs {st.median(b):.3f} diff {st.median(a)-st.median(b):.3f} CI[{ci[0]:.3f},{ci[1]:.3f}] ratio {st.median(a)/st.median(b):.3f} CI[{ratio[0]:.3f},{ratio[1]:.3f}] meanratio {st.mean(a)/st.mean(b):.3f} CVfull {st.pstdev(a)/st.mean(a)*100:.1f}% IQR/med {(sorted(a)[11]-sorted(a)[3])/st.median(a)*100:.1f}%")
# lambda repeat
import glob
print(open(base/'browser-download-20261228T180003.807843555Z-0-lambda_repeat_all.json').read()[:500])
