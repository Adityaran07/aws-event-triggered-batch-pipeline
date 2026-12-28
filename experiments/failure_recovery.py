"""Failure/recovery experiments: crash mid-load, redelivery, corrupt file, schema drift.

Crash model: pipeline commits once at end of file, so a crash before commit
rolls back the whole file (simulated by inserting N rows in a transaction
then closing without commit). Partial-commit variant commits every 10k
loaded rows, then crashes; recovery = rerun whole file.
"""
import csv, json, sqlite3, sys, time
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"src"))
from generate_data import generate
from pipeline import run_pipeline, init_db, validate

WORK=Path(__file__).parent/"results"/"failure_work"; WORK.mkdir(parents=True,exist_ok=True)
DATA=WORK/"data_100000.csv"
if not DATA.exists(): generate(str(DATA),100000,seed=42)

def counts(db):
    con=sqlite3.connect(db); out={}
    for t in ("events","events_nopk"):
        out[t]=con.execute(f"SELECT COUNT(*), COUNT(DISTINCT event_id) FROM {t}").fetchone()
    con.close(); return {k:{"rows":v[0],"distinct_ids":v[1],"duplicate_rows":v[0]-v[1]} for k,v in out.items()}

def crash_load(db,idempotent,crash_after,commit_every=None):
    """Insert validated rows; crash after crash_after loaded rows."""
    con=init_db(db); seen=set(); loaded=0
    stmt="INSERT OR IGNORE INTO events VALUES (?,?,?,?,?,?)" if idempotent else "INSERT INTO events_nopk VALUES (?,?,?,?,?,?)"
    with open(DATA,newline="") as f:
        for row in csv.DictReader(f):
            if validate(row,seen): continue
            seen.add(row["event_id"])
            cur=con.execute(stmt,(row["event_id"],row["timestamp"],row["symbol"],float(row["price"]),int(float(row["volume"])),str(DATA)))
            loaded+=cur.rowcount
            if commit_every and loaded%commit_every==0: con.commit()
            if loaded>=crash_after: break
    con.close()  # crash: uncommitted transaction rolls back
    return loaded

def scenario(name,fn):
    out={}
    for idem in (True,False):
        label="idempotent_pk" if idem else "no_pk"
        db=str(WORK/f"{name}_{label}.sqlite"); Path(db).unlink(missing_ok=True)
        t0=time.time(); info=fn(db,idem); info["wall_sec"]=round(time.time()-t0,3)
        info["table"]=counts(db)[ "events" if idem else "events_nopk"]
        out[label]=info
    return out

def clean_loaded():
    db=str(WORK/"clean.sqlite"); Path(db).unlink(missing_ok=True)
    s=run_pipeline(str(DATA),db,str(WORK/"q_clean.csv")); return s.rows_loaded

def main():
    expected=clean_loaded(); results={"input_rows":100000,"expected_loaded_clean":expected,"scenarios":{}}
    # 1 crash, single-transaction (current pipeline semantics)
    def crash_single(db,idem):
        crash_load(db,idem,50000); after=counts(db)
        s=run_pipeline(str(DATA),db,str(WORK/"q.csv"),idempotent=idem)
        return {"rows_before_recovery":after["events" if idem else "events_nopk"]["rows"],
                "recovery_loaded":s.rows_loaded,"lost_rows":expected-counts(db)["events" if idem else "events_nopk"]["distinct_ids"]}
    results["scenarios"]["crash_mid_load_single_txn"]=scenario("crash_single",crash_single)
    # 2 crash with partial commits every 10k
    def crash_partial(db,idem):
        crash_load(db,idem,50000,commit_every=10000); after=counts(db)
        s=run_pipeline(str(DATA),db,str(WORK/"q.csv"),idempotent=idem)
        c=counts(db)["events" if idem else "events_nopk"]
        return {"rows_before_recovery":after["events" if idem else "events_nopk"]["rows"],
                "recovery_loaded":s.rows_loaded,"duplicate_rows_after":c["duplicate_rows"],
                "lost_rows":expected-c["distinct_ids"]}
    results["scenarios"]["crash_mid_load_partial_commit_10k"]=scenario("crash_partial",crash_partial)
    # 3 duplicate redelivery (whole file twice, plus third time)
    def redeliver(db,idem):
        loads=[run_pipeline(str(DATA),db,str(WORK/"q.csv"),idempotent=idem).rows_loaded for _ in range(3)]
        c=counts(db)["events" if idem else "events_nopk"]
        return {"loaded_per_delivery":loads,"duplicate_rows_after":c["duplicate_rows"],"lost_rows":expected-c["distinct_ids"]}
    results["scenarios"]["duplicate_redelivery_x3"]=scenario("redeliver",redeliver)
    # 4 truncated/corrupt file: first 40% bytes, then redeliver full file
    trunc=WORK/"truncated.csv"; trunc.write_bytes(DATA.read_bytes()[:int(DATA.stat().st_size*0.4)])
    def corrupt(db,idem):
        try: s1=run_pipeline(str(trunc),db,str(WORK/"q.csv"),idempotent=idem); first=s1.rows_loaded; err=None
        except Exception as e: first=None; err=f"{type(e).__name__}: {e}"
        s2=run_pipeline(str(DATA),db,str(WORK/"q.csv"),idempotent=idem)
        c=counts(db)["events" if idem else "events_nopk"]
        return {"truncated_loaded":first,"error":err,"recovery_loaded":s2.rows_loaded,
                "duplicate_rows_after":c["duplicate_rows"],"lost_rows":expected-c["distinct_ids"]}
    results["scenarios"]["truncated_file_then_full_redelivery"]=scenario("trunc",corrupt)
    # 5 schema drift: price column renamed -> all rows missing_price quarantined
    drift=WORK/"drift.csv"
    with open(DATA) as fin, open(drift,"w",newline="") as fout:
        r=csv.reader(fin); w=csv.writer(fout); h=next(r); h[h.index("price")]="unit_price"; w.writerow(h)
        for i,row in enumerate(r):
            if i>=10000: break
            w.writerow(row)
    def schema(db,idem):
        s=run_pipeline(str(drift),db,str(WORK/"q.csv"),idempotent=idem)
        return {"rows_in":s.rows_in,"loaded":s.rows_loaded,"quarantined":s.rows_quarantined,"by_reason":s.quarantine_by_reason}
    results["scenarios"]["schema_drift_price_renamed_10k"]=scenario("drift",schema)
    out=Path(__file__).parent/"results"/"failure_recovery.json"
    out.write_text(json.dumps(results,indent=2)); print(json.dumps(results,indent=2)); print("wrote",out)
if __name__=="__main__": main()
