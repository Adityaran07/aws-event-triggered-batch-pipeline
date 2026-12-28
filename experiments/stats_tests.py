"""Mann-Whitney U comparisons with Holm correction (scipy)."""
import argparse, json
from collections import defaultdict
from scipy.stats import mannwhitneyu

def holm(pvals):
    m=len(pvals); order=sorted(range(m), key=lambda i:pvals[i]); adj=[0]*m; prev=0
    for rank,i in enumerate(order):
        prev=max(prev,(m-rank)*pvals[i]); adj[i]=min(1.0,prev)
    return adj

def main():
    ap=argparse.ArgumentParser(); ap.add_argument("results"); ap.add_argument("--out",default=None); a=ap.parse_args()
    recs=[json.loads(l) for l in open(a.results) if l.strip()]
    g=defaultdict(list)
    for r in recs: g[(r["rows"],r["config"])].append(r["first_run"]["runtime_sec"])
    tests=[]
    for rows in sorted({r["rows"] for r in recs}):
        for other in ("no_validation","no_idempotency"):
            x,y=g[(rows,"full")],g[(rows,other)]
            u,p=mannwhitneyu(x,y,alternative="two-sided")
            # rank-biserial effect size
            r_rb=1-(2*u)/(len(x)*len(y))
            # Cliff's delta: P(full>other)-P(full<other); equals -rank_biserial sign convention here
            gt=sum(1 for a in x for b in y if a>b); lt=sum(1 for a in x for b in y if a<b)
            cliffs=(gt-lt)/(len(x)*len(y))
            tests.append({"rows":rows,"comparison":f"full vs {other}","n_full":len(x),"n_other":len(y),
                          "U":float(u),"p_raw":float(p),"rank_biserial_r":round(r_rb,3),"cliffs_delta_full_minus_other":round(cliffs,3)})
    for t,pa in zip(tests,holm([t["p_raw"] for t in tests])): t["p_holm"]=pa
    print(json.dumps(tests,indent=2))
    if a.out: json.dump(tests,open(a.out,"w"),indent=2)
if __name__=="__main__": main()
