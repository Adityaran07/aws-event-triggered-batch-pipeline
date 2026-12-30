import sys,time,statistics as st,cProfile,pstats,io,os,csv
sys.path.insert(0,"/home/hatch/workspace/projects/aws-pipeline-journal/repo/src")
from pipeline import run_pipeline, validate
src="/home/hatch/workspace/projects/aws-pipeline-journal/repo/experiments/data/exp_100000_1.csv"
# verify counts first
s=run_pipeline(src,"/tmp/prof.db","/tmp/profq.csv",True,True);print("full check",s)
os.remove("/tmp/prof.db")
s=run_pipeline(src,"/tmp/prof.db","/tmp/profq.csv",False,True);print("noval check",s)
# timing reps alternating order to reduce drift
times={"full":[],"noval":[]}
for i in range(7):
 for name,ve in ([("full",True),("noval",False)] if i%2==0 else [("noval",False),("full",True)]):
  db=f"/tmp/prof_{name}.db"
  if os.path.exists(db):os.remove(db)
  t=time.perf_counter();run_pipeline(src,db,"/tmp/profq.csv",ve,True);times[name].append(time.perf_counter()-t)
print({k:(round(st.median(v),3),[round(x,3) for x in v]) for k,v in times.items()})
# isolated validate loop on parsed rows
rows=list(csv.DictReader(open(src)))
for trial in range(3):
 seen=set();t=time.perf_counter();c=0
 for r in rows:
  if validate(r,seen) is None: seen.add(r["event_id"]);c+=1
 print("validate-only",round(time.perf_counter()-t,3),c)
# cProfile full
if os.path.exists("/tmp/prof.db"):os.remove("/tmp/prof.db")
pr=cProfile.Profile();pr.enable();run_pipeline(src,"/tmp/prof.db","/tmp/profq.csv",True,True);pr.disable()
sio=io.StringIO();pstats.Stats(pr,stream=sio).sort_stats("cumulative").print_stats(18);print(sio.getvalue())
