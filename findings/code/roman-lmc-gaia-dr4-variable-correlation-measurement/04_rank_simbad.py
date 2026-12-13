import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# Ranked unknown-objects table (Amendment A2) + fresh SIMBAD TAP cones for top-60 N4 passers.
# SIMBAD TAP pattern (endpoint/table) copied from code/lmcvar/24_zz_known.py (read-only reference).
import io, time, datetime
import numpy as np, pandas as pd, requests
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),"..",".."))
W=os.path.join(ROOT,"work/muse_gaiadr4varlmc"); RAW=os.path.join(W,"raw"); RES=os.path.join(W,"results")
L=[]
def p(s=""):
    print(s,flush=True); L.append(str(s))
c=pd.read_csv(os.path.join(RES,"candidates_pre_simbad.csv"))
def ist(col): return c[col].astype(str).str.lower().isin(["true","1","1.0","t"]) if col in c else pd.Series(False,index=c.index)
n4=c.n4_catalogue_ok.astype(str).str.lower().isin(["true","1","1.0","t"])
matched=c.sep_any_as.values<=0.3
def tier(r):
    if (r.in_rrlyrae==True) or (r.in_cepheid==True): return "T1_RR_CEP"
    if r.n4_bool and r.in_eclipsing_binary==True: return "T2_ECL"
    if r.n4_bool and r.in_short_timescale==True and np.isfinite(r.period_d): return "T3_SHORT"
    if r.n4_bool and r.in_rotation_modulation==True: return "T4_ROT"
    if r.n4_bool and r.cand_subcase=="matched_outside_boxes": return "T5_MATCHED_OUTSIDE"
    if r.n4_bool and r.cand_subcase=="no_roman_03as" and r.dist_nearest_valid_as<=60: return "T6_UNMATCHED_NEAR"
    if r.n4_bool and r.in_long_period_variable==True: return "T7_LPV"
    return "T8_N4FAIL_OR_REST"
c["n4_bool"]=n4
bools={}
for k in ["rrlyrae","cepheid","eclipsing_binary","short_timescale","long_period_variable","rotation_modulation"]:
    bools["in_"+k]=ist("in_"+k)
    c["in_"+k]=bools["in_"+k]
c["tier"]=c.apply(tier,axis=1)
order={"T1_RR_CEP":1,"T2_ECL":2,"T3_SHORT":3,"T4_ROT":4,"T5_MATCHED_OUTSIDE":5,"T6_UNMATCHED_NEAR":6,"T7_LPV":7,"T8_N4FAIL_OR_REST":8}
c["_tord"]=c.tier.map(order); c["_prob"]=pd.to_numeric(c.classifier_prob,errors="coerce")
c=c.sort_values(["_tord","_prob","phot_g_mean_mag","source_id"],ascending=[True,False,True,True],na_position="last").reset_index(drop=True)
c["rank"]=np.arange(1,len(c)+1)
p("tier counts:\n"+c.tier.value_counts().sort_index().to_string())
tables=[]
for k in ["rrlyrae","cepheid","eclipsing_binary","short_timescale","long_period_variable","rotation_modulation"]:
    tables.append(np.where(c["in_"+k].values,k,""))
c["dr4_tables"]=["+".join([x for x in row if x]) for row in zip(*tables)] if tables else ""
c["gate_N1"]="pass (hull+pm+specific table)"
c["gate_N2"]=np.where(c.in_dr3vari.astype(str).str.lower().isin(["true","1"]),"FAIL in DR3 vari (should not happen)","pass (no DR3 id, no ext_all<2as)") if False else "pass"
c["gate_N3"]=np.where(c.cand_subcase.values=="matched_outside_boxes","pass (matched, outside HB+strip)","pass (no Roman<0.3as)")
c["gate_N4"]=np.where(c.n4_bool,"pass","FAIL catalogue-real (matched counterpart not common-valid/sharp/ext, or n/a)")
c["ext_disposition"]=np.where(np.isfinite(pd.to_numeric(c.sep_ext2_as,errors="coerce")),"ext_all nearest "+c.ext_cat.astype(str)+" "+c.ext_vtype.astype(str)+" sep="+pd.to_numeric(c.sep_ext2_as,errors="coerce").round(2).astype(str)+"as","no ext_all within 2as")
c["roman_status"]=np.where(c.cand_subcase.values=="matched_outside_boxes",
    "matched F158=%.2f F146(mean1018)=%.2f c062=%.2f c106=%.2f parentS=%s parentP=%s bothsat<=0.2=%s"%(0,0,0,0,0,0,0) if False else "matched (see roman_* cols)",
    "no Roman row<0.3as; nearest valid %.1f arcsec"%0 if False else "unmatched")
cols=["rank","tier","source_id","dr4_tables","classifier","classifier_prob","period_d","period_src","phot_g_mean_mag","bp_rp",
 "ra_prop","dec_prop","cand_subcase","roman_m_f158","roman_mean1018","roman_c062_158","roman_c106_158","roman_c129_158",
 "roman_parentS","roman_parentP","roman_bothsat_le02","dist_nearest_valid_as","ext_cat","ext_vtype","ext_name","sep_ext2_as","in_dr3vari",
 "gate_N1","gate_N2","gate_N3","gate_N4","ext_disposition"]
keep=[x for x in cols if x in c.columns]
c[keep].to_csv(os.path.join(RES,"unknown_objects_ranked_pre_simbad.csv"),index=False)
# SIMBAD fresh cones top60 N4 passers
short=c[c.n4_bool].head(60).copy()
p("SIMBAD shortlist n=%d tiers=%s"%(len(short),short.tier.value_counts().to_dict()))
TAP="https://simbad.cfa.harvard.edu/simbad/sim-tap/sync"
HDR={"User-Agent":"sky-gaiadr4varlmc-measurement/1.0 public-data research read-only TAP"}
Q=chr(39)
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
# canary: a known ext_all SIMBAD object position must return >=1 hit within 2as
ext=pd.read_parquet(os.path.join(ROOT,"work/lmcvar/ext/ext_all.parquet"))
srow=ext[(ext.cat=="SIMBAD")].iloc[100]
can=simtap("simbad_canary",srow.ra,srow.dec)
canok = can is not None and len(can)>=1
log("SIMBAD CANARY %s object=%s type=%s n=%s"%("PASSED" if canok else "FAILED",srow["name"],srow.vtype,(None if can is None else len(can))))
rows=[]
short_iter = short.iterrows() if canok else []
if not canok: log("SIMBAD CANARY FAILED: shortlist queries NOT attempted (recorded NOT_CHECKED for all)")
for _,r in short_iter:
    sid=str(int(r.source_id)) if np.isfinite(r.source_id) else str(r.source_id)
    df=simtap("simbad_"+sid,r.ra_prop,r.dec_prop)
    if df is None: verdict="NOT_CHECKED (SIMBAD query failed)"
    elif len(df)==0: verdict="pass N5 (no SIMBAD<2as)"
    else: verdict="FAIL N5 SIMBAD hit: "+" ".join(df.main_id.astype(str).tolist()[:3])+" ("+" ".join(df.otype.astype(str).tolist()[:3])+")"
    rows.append(dict(source_id=sid,rank=int(r["rank"]),tier=r.tier,simbad_n=(None if df is None else len(df)),simbad_main_id=(" ".join(df.main_id.astype(str).tolist()) if df is not None and len(df) else ""),gate_N5=verdict))
    p("SIMBAD rank=%d sid=%s n=%s verdict=%s"%(r["rank"],sid,(None if df is None else len(df)),verdict))
sr=pd.DataFrame(rows); sr.to_csv(os.path.join(RES,"simbad_disposition.csv"),index=False)
c["source_id"]=c.source_id.astype(str)
c2=c.merge(sr[["source_id","gate_N5"]],on="source_id",how="left")
c2["final_verdict"]=np.where(c2.n4_bool&c2.gate_N5.astype(str).str.startswith("pass N5"),
    "CANDIDATE (unconfirmed): passes N1-N5 (catalogue-level; not pixel-checked)",
    np.where(c2.n4_bool,"not claimed (SIMBAD hit or not checked / not in top-60 shortlist)","fail (see gate cols)"))
c2[keep+["gate_N5","final_verdict"] if "gate_N5" in c2 else keep].to_csv(os.path.join(RES,"unknown_objects_ranked.csv"),index=False)
p("final candidates passing N1-N5=%d"%int((c2.final_verdict.str.startswith("CANDIDATE")).sum()))
p(c2[c2.final_verdict.str.startswith("CANDIDATE")][["rank","tier","source_id","dr4_tables","classifier","phot_g_mean_mag"]].to_string() if (c2.final_verdict.str.startswith("CANDIDATE")).any() else "none")
open(os.path.join(W,"04_rank_simbad.log.txt"),"w").write(chr(10).join(L)+chr(10))
print("DONE04")
