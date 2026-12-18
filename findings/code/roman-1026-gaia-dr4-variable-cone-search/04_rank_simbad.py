import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# Fresh SIMBAD cones (gate N4) for top-60 pre-SIMBAD passers + NED attempt (NOT CHECKED
# if it fails) + Skydex index match for finalists. Frozen RULES 2026-12-14T09:30Z.
# SIMBAD pattern copied from sibling muse_gaiadr4varlmc/04 (lmcvar working form).
import io, time, datetime, subprocess, sys
import numpy as np, pandas as pd, requests
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),"..",".."))
W=os.path.join(ROOT,"work/muse_gaiadr41026var"); RAW=os.path.join(W,"raw"); RES=os.path.join(W,"results")
L=[]
def p(s=""):
    print(s,flush=True); L.append(str(s))
def slog(msg):
    line="["+datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")+"] "+msg
    p(line)
    with open(os.path.join(RAW,"simbad_query_log.txt"),"a") as f: f.write(line+"\n")
c=pd.read_csv(os.path.join(RES,"candidates_pre_simbad.csv"))
short=c.head(60).copy()
p("pre-SIMBAD passers=%d shortlist(top60)=%d"%(len(c),len(short)))
HDR={"User-Agent":"sky-gaiadr41026var/1.0 public-data research read-only TAP"}
def simtap(name,ra,dec,tries=3):
    adql="SELECT main_id, otype, ra, dec, DISTANCE(POINT('ICRS',ra,dec),POINT('ICRS',"+format(float(ra),".6f")+","+format(float(dec),".6f")+") )*3600 AS sep FROM basic WHERE 1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',"+format(float(ra),".6f")+","+format(float(dec),".6f")+","+format(2.0/3600,".6f")+")) ORDER BY sep"
    with open(os.path.join(RAW,name+".adql.txt"),"w") as f: f.write(adql+"\n")
    for a in range(tries):
        try:
            r=requests.post("https://simbad.cfa.harvard.edu/simbad/sim-tap/sync",data=dict(REQUEST="doQuery",LANG="ADQL",FORMAT="csv",QUERY=adql),headers=HDR,timeout=90)
            if r.status_code!=200 or r.text.lstrip().startswith("<"):
                slog(name+" FAILED HTTP %d head=%r"%(r.status_code,r.text[:160])); time.sleep([5,15][min(a,1)]); continue
            df=pd.read_csv(io.StringIO(r.text)); df.to_csv(os.path.join(RAW,name+".csv"),index=False)
            slog(name+" OK n=%d"%len(df)); return df
        except Exception as e:
            slog(name+" FAILED %s %s"%(type(e).__name__,e)); time.sleep([5,15][min(a,1)])
    return None
# canary on a known ext_all SIMBAD object (service canary; field-independent)
ext=pd.read_parquet(os.path.join(ROOT,"work/lmcvar/ext/ext_all.parquet"))
srow=ext[ext.cat=="SIMBAD"].iloc[100]
can=simtap("simbad_canary",srow.ra,srow.dec)
canok=can is not None and len(can)>=1
slog("SIMBAD CANARY %s object=%s type=%s n=%s"%("PASSED" if canok else "FAILED",srow["name"],srow.vtype,(None if can is None else len(can))))
rows=[]
if canok:
    for _,r in short.iterrows():
        sid=str(int(r.source_id))
        df=simtap("simbad_"+sid,r.ra_prop,r.dec_prop)
        if df is None: verdict="NOT_CHECKED (SIMBAD query failed)"
        elif len(df)==0: verdict="pass N4 (no SIMBAD<2as)"
        else: verdict="FAIL N4 SIMBAD hit: "+" ".join(df.main_id.astype(str).tolist()[:3])+" ("+" ".join(df.otype.astype(str).tolist()[:3])+")"
        rows.append(dict(source_id=sid,rank=int(r["rank"]),tier=r.tier,simbad_n=(None if df is None else len(df)),
                         simbad_main_id=(" ".join(df.main_id.astype(str).tolist()) if df is not None and len(df) else ""),gate_N4=verdict))
        p("SIMBAD rank=%d sid=%s n=%s %s"%(r["rank"],sid,(None if df is None else len(df)),verdict))
else:
    slog("SIMBAD CANARY FAILED: shortlist NOT attempted; all N4=NOT_CHECKED")
sr=pd.DataFrame(rows); sr.to_csv(os.path.join(RES,"simbad_disposition.csv"),index=False)
# NED attempt (same shortlist): TAP endpoint probe with canary position; failure = NOT CHECKED.
ned_rows=[]
def nedtap(name,ra,dec):
    adql="SELECT TOP 5 ra,dec FROM ned.objects WHERE 1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',"+format(float(ra),".6f")+","+format(float(dec),".6f")+","+format(2.0/3600,".6f")+") )"
    with open(os.path.join(RAW,name+".adql.txt"),"w") as f: f.write(adql+"\n")
    try:
        r=requests.post("https://ned.ipac.caltech.edu/cgi-bin/nedsearch",data=dict(REQUEST="doQuery",LANG="ADQL",FORMAT="csv",QUERY=adql),headers=HDR,timeout=60)
        if r.status_code!=200 or r.text.lstrip().startswith("<"):
            slog(name+" NED FAILED HTTP %d head=%r"%(r.status_code,r.text[:160])); return None
        df=pd.read_csv(io.StringIO(r.text)); df.to_csv(os.path.join(RAW,name+".csv"),index=False)
        slog(name+" NED OK n=%d"%len(df)); return df
    except Exception as e:
        slog(name+" NED FAILED %s %s"%(type(e).__name__,e)); return None
ned_can=nedtap("ned_canary",srow.ra,srow.dec)
ned_ok = ned_can is not None
slog("NED CANARY %s"%("PASSED" if ned_ok else "FAILED -> NED NOT CHECKED for all shortlist"))
if ned_ok:
    for _,r in short.iterrows():
        sid=str(int(r.source_id)); df=nedtap("ned_"+sid,r.ra_prop,r.dec_prop)
        v="NOT CHECKED (NED query failed)" if df is None else ("no NED<2as" if len(df)==0 else "NED hit n=%d"%len(df))
        ned_rows.append(dict(source_id=sid,ned_n=(None if df is None else len(df)),ned_verdict=v))
else:
    for _,r in short.iterrows():
        ned_rows.append(dict(source_id=str(int(r.source_id)),ned_n=None,ned_verdict="NOT CHECKED (NED canary failed)"))
nr=pd.DataFrame(ned_rows); nr.to_csv(os.path.join(RES,"ned_disposition.csv"),index=False)
# merge verdicts
c["source_id_str"]=c.source_id.astype("int64").astype(str)
if len(sr):
    m=sr.set_index("source_id"); c["gate_N4"]=[m.gate_N4.get(s,"not freshly checked (outside top-60 shortlist)") for s in c.source_id_str]
    c["simbad_n"]=[m.simbad_n.get(s,np.nan) if s in m.index else np.nan for s in c.source_id_str]
    c["simbad_main_id"]=[m.simbad_main_id.get(s,"") if s in m.index else "" for s in c.source_id_str]
else:
    c["gate_N4"]="NOT_CHECKED (SIMBAD canary failed)"; c["simbad_n"]=np.nan; c["simbad_main_id"]=""
mn=nr.set_index("source_id") if len(nr) else None
c["ned_verdict"]=[(mn.ned_verdict.get(s,"not checked (outside shortlist)") if mn is not None else "NOT CHECKED") for s in c.source_id_str]
c["final_verdict"]=np.where(c.gate_N4.astype(str).str.startswith("pass N4"),"PASS_N1_N4","not claimed")
keep=[x for x in ["rank","tier","source_id","classifier","classifier_prob","period_d","period_src","phot_g_mean_mag","bp_rp","ruwe","ra_prop","dec_prop","cand_subcase","sep_any_as","dist_nearest_snr5_as","roman_mag_f146","roman_snr","roman_sharpness","roman_det","roman_x","roman_y","in_rrlyrae","in_cepheid","in_eclipsing_binary","in_short_timescale","in_long_period_variable","in_rotation_modulation","in_dr3vari","gate_N4","simbad_n","simbad_main_id","ned_verdict","final_verdict"] if x in c.columns]
c[keep].to_csv(os.path.join(RES,"candidates_ranked.csv"),index=False)
npass=int((c.final_verdict=="PASS_N1_N4").sum())
p("PASS N1-N4=%d"%npass)
if npass: p(c[c.final_verdict=="PASS_N1_N4"][["rank","tier","source_id","classifier","phot_g_mean_mag","ned_verdict"]].to_string())
# Skydex index match for PASS_N1_N4 (or pre-SIMBAD top20 if none) at 10 arcsec
sky_src=c[c.final_verdict=="PASS_N1_N4"] if npass else c.head(20)
sky_note="finalists PASS_N1_N4" if npass else "none pass N4; top20 pre-SIMBAD checked instead"
if len(sky_src):
    tmp=os.path.join(RES,"skydex_query.csv"); sky_src[["source_id","ra_prop","dec_prop"]].rename(columns={"ra_prop":"ra","dec_prop":"dec"}).to_csv(tmp,index=False)
    out=os.path.join(RES,"skydex_matches.csv")
    try:
        r=subprocess.run([os.path.join(ROOT,".venv/bin/python"),"code/skydex/match.py","--csv",tmp,"--ra-col","ra","--dec-col","dec","--id-col","source_id","--radius","10","--out",out],
                         cwd=ROOT,capture_output=True,text=True,timeout=600)
        p("SKYDEX (%s) rc=%d\n%s"%(sky_note,r.returncode,(r.stdout or "")[:3000]))
        if r.returncode!=0: p("SKYDEX STDERR %s"%((r.stderr or "")[:1000]))
    except Exception as e:
        p("SKYDEX FAILED %s %s (recorded; index version in log)"%(type(e).__name__,e))
else:
    p("SKYDEX no sources to query")
open(os.path.join(W,"04_rank_simbad.log.txt"),"w").write(chr(10).join(L)+chr(10))
p("DONE04")
