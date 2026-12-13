import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# Fresh SIMBAD cones for top-60 finalists (frozen ranking pre-SIMBAD) + final verdicts. Pattern from gaiadr4varlmc 04.
import io, time, datetime
import numpy as np, pandas as pd, requests
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),"..",".."))
W=os.path.join(ROOT,"work/muse_gaiadr4lmcpm"); RAW=os.path.join(W,"raw"); RES=os.path.join(W,"results")
L=[]
def p(s=""):
    print(s,flush=True); L.append(str(s))
F=pd.read_csv(os.path.join(RES,"finalists_pre_simbad.csv"))
p("finalists=%d verdict_pre=%s"%(len(F),F.verdict_pre.value_counts().to_dict()))
TAP="https://simbad.cfa.harvard.edu/simbad/sim-tap/sync"
HDR={"User-Agent":"sky-gaiadr4lmcpm-measurement/1.0 public-data research read-only TAP"}
def log(msg):
    line="["+datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")+"] "+msg
    print(line,flush=True)
    with open(os.path.join(RAW,"simbad_query_log.txt"),"a") as f: f.write(line+"\n")
def simtap(name,ra,dec,tries=2):
    adql="SELECT main_id, otype, ra, dec, DISTANCE(POINT('ICRS',ra,dec),POINT('ICRS',"+format(float(ra),".6f")+chr(44)+format(float(dec),".6f")+"))*3600 AS sep FROM basic WHERE 1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',"+format(float(ra),".6f")+chr(44)+format(float(dec),".6f")+chr(44)+format(2.0/3600,".6f")+')) ORDER BY sep'
    with open(os.path.join(RAW,name+".adql.txt"),"w") as f: f.write(adql+"\n")
    for a in range(tries):
        try:
            r=requests.post(TAP,data=dict(REQUEST="doQuery",LANG="ADQL",FORMAT="csv",QUERY=adql),headers=HDR,timeout=90)
            if r.status_code!=200 or r.text.lstrip().startswith("<"):
                log(name+" FAILED HTTP %d head=%r"%(r.status_code,r.text[:200])); time.sleep(2); continue
            df=pd.read_csv(io.StringIO(r.text)); df.to_csv(os.path.join(RAW,name+".csv"),index=False)
            log("%s OK n=%d"%(name,len(df))); return df
        except Exception as e:
            log(name+" FAILED %s %s"%(type(e).__name__,e)); time.sleep(2)
    return None
ext=pd.read_parquet(os.path.join(ROOT,"work/lmcvar/ext/ext_all.parquet"))
srow=ext[(ext.cat=="SIMBAD")].iloc[100]
can=simtap("simbad_canary",srow.ra,srow.dec)
canok = can is not None and len(can)>=1
log("SIMBAD CANARY %s object=%s type=%s n=%s"%("PASSED" if canok else "FAILED",srow["name"],srow.vtype,(None if can is None else len(can))))
short=F.head(60).copy() if canok else F.iloc[0:0].copy()
rows=[]
for _,r in short.iterrows():
    sid=str(int(r.source_id))
    df=simtap("simbad_"+sid,r.ra_prop,r.dec_prop)
    if df is None: verdict="NOT_CHECKED (SIMBAD query failed)"; nn=np.nan; mid=""
    elif len(df)==0: verdict="pass (no SIMBAD<2as)"; nn=0; mid=""
    else: verdict="FAIL SIMBAD hit: "+" ".join(df.main_id.astype(str).tolist()[:3]); nn=len(df); mid=" ".join(df.main_id.astype(str).tolist()[:5])
    rows.append(dict(source_id=sid,simbad_n=nn,simbad_main_id=mid,gate_simbad=verdict))
    p("SIMBAD sid=%s rank_pre=%s n=%s %s"%(sid,int(r.rank_pre),nn,verdict))
sr=pd.DataFrame(rows); sr.to_csv(os.path.join(RES,"simbad_disposition.csv"),index=False)
F["source_id"]=F.source_id.astype(str)
if len(sr): F=F.merge(sr,on="source_id",how="left")
else: F["gate_simbad"]="NOT_CHECKED (canary failed; no shortlist queried)"; F["simbad_n"]=np.nan; F["simbad_main_id"]=""
def final_verdict(r):
    if r.verdict_pre=="foreground-supported":
        return "foreground-supported", r.verdict_reason_pre
    if r.verdict_pre=="control-consistent":
        extra=""
        if isinstance(getattr(r,"gate_simbad",None),str) and r.gate_simbad.startswith("FAIL"): extra="; SIMBAD hit"
        return "control-consistent", r.verdict_reason_pre+extra
    # provisional runaway
    g=getattr(r,"gate_simbad",None)
    if isinstance(g,str) and g.startswith("pass"):
        return "runaway candidate","passes all frozen gates incl. fresh SIMBAD no-hit (unconfirmed)"
    if isinstance(g,str) and (g.startswith("FAIL") or g.startswith("NOT_CHECKED")):
        return "control-consistent","SIMBAD: "+g
    return "runaway candidate (SIMBAD pending)","passes frozen gates pre-SIMBAD; outside top-60 SIMBAD shortlist (not freshly checked)"
fv=[final_verdict(r) for r in F.itertuples()]
F["verdict"]=[x[0] for x in fv]; F["verdict_reason"]=[x[1] for x in fv]
order_map={"runaway candidate":1,"runaway candidate (SIMBAD pending)":2,"foreground-supported":3,"control-consistent":4}
F["_ord"]=F.verdict.map(order_map)
F=F.sort_values(["_ord","D","source_id"],ascending=[True,False,True]).reset_index(drop=True)
F["rank"]=np.arange(1,len(F)+1)
F=F.drop(columns=[c for c in F.columns if c=="_ord"],errors="ignore")
F.to_csv(os.path.join(RES,"finalists_final.csv"),index=False)
p("final verdict counts:\n"+F.verdict.value_counts().to_string())
p(F[F.verdict.str.startswith("runaway")][["rank","source_id","D","offset","phot_g_mean_mag","roman_tier","roman_m_f158"]].to_string() if F.verdict.str.startswith("runaway").any() else "no runaway candidates")
open(os.path.join(W,"04_simbad_verdicts.log.txt"),"w").write(chr(10).join(L)+chr(10))
print("DONE04")
