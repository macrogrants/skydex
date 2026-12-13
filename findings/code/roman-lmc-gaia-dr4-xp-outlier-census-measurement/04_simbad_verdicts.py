import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# Fresh SIMBAD TAP cones top-60 finalists (frozen ranking) + final verdicts. Pattern copied from muse_gaiadr4varlmc 04.
import io, time, datetime
import numpy as np, pandas as pd, requests
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),"..",".."))
W=os.path.join(ROOT,"work/muse_gaiadr4lmcxp"); RAW=os.path.join(W,"raw"); RES=os.path.join(W,"results")
L=[]
def p(s=""):
    print(s,flush=True); L.append(str(s))
c=pd.read_csv(os.path.join(RES,"finalists_pre_simbad.csv"),dtype={"source_id":str})
p("finalists_pre=%d verdict_pre=%s"%(len(c),c.verdict_pre.value_counts().to_dict()))
# frozen SIMBAD ranking: passes_pre first by (n_channels desc, TierP>TierS>None, G asc, source_id asc); top60 of those only
tierord={"TierP":0,"TierS":1,"None":2}
cand=c[c.verdict_pre=="passes_pre_simbad"].copy()
cand["_t"]=cand.roman_tier.map(tierord)
cand=cand.sort_values(["n_channels","_t","phot_g_mean_mag","source_id"],ascending=[False,True,True,True]).reset_index(drop=True)
short=cand.head(60).copy()
p("simbad shortlist n=%d tiers=%s"%(len(short),short.roman_tier.value_counts().to_dict()))
TAP="https://simbad.cfa.harvard.edu/simbad/sim-tap/sync"
HDR={"User-Agent":"sky-gaiadr4lmcxp-measurement/1.0 public-data research read-only TAP"}
def log(msg):
    line="["+datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")+"] "+msg
    print(line,flush=True)
    with open(os.path.join(RAW,"simbad_query_log.txt"),"a") as f: f.write(line+"\n")
def simtap(name,ra,dec,tries=2):
    _cf=os.path.join(RAW,name+".csv")
    if os.path.exists(_cf):
        _df=pd.read_csv(_cf); log(name+" cached reuse n=%d"%len(_df)); return _df
    adql="SELECT main_id, otype, ra, dec, DISTANCE(POINT("+chr(39)+"ICRS"+chr(39)+",ra,dec),POINT("+chr(39)+"ICRS"+chr(39)+","+format(float(ra),".6f")+","+format(float(dec),".6f")+") )*3600 AS sep FROM basic WHERE 1=CONTAINS(POINT("+chr(39)+"ICRS"+chr(39)+",ra,dec),CIRCLE("+chr(39)+"ICRS"+chr(39)+","+format(float(ra),".6f")+","+format(float(dec),".6f")+","+format(2.0/3600,".6f")+")) ORDER BY sep"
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
canok=can is not None and len(can)>=1
log("SIMBAD CANARY %s object=%s type=%s n=%s"%("PASSED" if canok else "FAILED",srow["name"],srow.vtype,(None if can is None else len(can))))
rows=[]
if not canok: log("SIMBAD CANARY FAILED: shortlist NOT attempted (NOT_CHECKED for all shortlist)")
for _,r in (short.iterrows() if canok else []):
    sid=str(r.source_id)
    df=simtap("simbad_"+sid,r.ra_prop,r.dec_prop)
    if df is None: verdict="NOT_CHECKED (SIMBAD query failed)"
    elif len(df)==0: verdict="pass (no SIMBAD<2as)"
    else: verdict="FAIL SIMBAD hit: "+" ".join(df.main_id.astype(str).tolist()[:3])+" ("+" ".join(df.otype.astype(str).tolist()[:3])+")"
    rows.append(dict(source_id=sid,simbad_n=(None if df is None else len(df)),
        simbad_main_id=(" ".join(df.main_id.astype(str).tolist()) if df is not None and len(df) else ""),
        simbad_otype=(" ".join(df.otype.astype(str).tolist()) if df is not None and len(df) else ""),
        simbad_verdict=verdict))
    p("SIMBAD sid=%s n=%s %s"%(sid,(None if df is None else len(df)),verdict))
sr=pd.DataFrame(rows)
if len(sr): sr.to_csv(os.path.join(RES,"simbad_disposition.csv"),index=False)
else: pd.DataFrame(columns=["source_id","simbad_n","simbad_main_id","simbad_otype","simbad_verdict"]).to_csv(os.path.join(RES,"simbad_disposition.csv"),index=False)
c=c.merge(sr,on="source_id",how="left") if len(sr) else c.assign(simbad_n=np.nan,simbad_main_id="",simbad_otype="",simbad_verdict=np.nan)
def final(r):
    if r.verdict_pre=="known-match (ext_all)": return "known-match","ext_all <2as (see ext_cat/vtype/sep cols)"
    if r.verdict_pre=="control-consistent": return "control-consistent",str(r.verdict_reason_pre)
    # passes_pre_simbad
    _sv=getattr(r,"simbad_verdict",np.nan)
    sv=str(_sv) if pd.notna(_sv) else ""
    if sv.startswith("pass"): return "unknown candidate","passes frozen XP+Roman+ext+freshSIMBAD gates"
    if sv.startswith("FAIL"): return "known-match","fresh SIMBAD hit: "+sv
    if sv.startswith("NOT_CHECKED"): return "control-consistent","fresh SIMBAD NOT_CHECKED inside top-60 shortlist"
    return "unknown candidate (SIMBAD pending)","passes frozen XP+Roman+ext gates; outside top-60 fresh-SIMBAD shortlist"
fv=[final(r) for r in c.itertuples()]
c["verdict"]=[x[0] for x in fv]; c["verdict_reason"]=[x[1] for x in fv]
ordmap={"unknown candidate":1,"unknown candidate (SIMBAD pending)":2,"known-match":3,"control-consistent":4}
c["_o"]=c.verdict.map(ordmap); c["_t"]=c.roman_tier.map(tierord)
c=c.sort_values(["_o","n_channels","_t","phot_g_mean_mag","source_id"],ascending=[True,False,True,True,True]).reset_index(drop=True)
c["rank"]=np.arange(1,len(c)+1)
c.to_csv(os.path.join(RES,"unknown_objects_ranked.csv"),index=False)
p("verdicts=%s"%c.verdict.value_counts().to_dict())
unk=c[c.verdict.str.startswith("unknown candidate")]
if len(unk):
    p(unk[["rank","verdict","source_id","channels","roman_tier","phot_g_mean_mag","bp_rp","teff_gspphot"]].head(30).to_string())
open(os.path.join(W,"04_simbad.log.txt"),"w").write(chr(10).join(L)+chr(10))
print("DONE04")
