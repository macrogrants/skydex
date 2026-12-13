import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
"""Dedupe + Skydex + SIMBAD checks for Tier-2 pixel passers (RULES 2026-12-13).
Inputs: pixel_quant.csv, pixel_classifications.csv (tid, visual_class).
Pixel PASS = pixel_quant_pass AND visual_class in {S,G}. Dedupe tables and
Skydex/SIMBAD only for passers; non-passers recorded NOT APPLICABLE."""
import io, time, subprocess, warnings, json
warnings.simplefilter("ignore")
import numpy as np, pandas as pd, requests
from scipy.spatial import cKDTree
Q=pd.read_csv("work/muse_voiddwarfs/pixel_quant.csv")
C=pd.read_csv("work/muse_voiddwarfs/pixel_classifications.csv")
M=Q.merge(C,on="tid",how="left")
M["visual_class"]=M["visual_class"].fillna("U")
M["pixel_pass"]=(M.pixel_quant_pass==True)&(M.visual_class.isin(["S","G"]))
def unit(ra,dec):
    ra,dec=np.radians(np.asarray(ra,float)),np.radians(np.asarray(dec,float))
    return np.c_[np.cos(dec)*np.cos(ra),np.cos(dec)*np.sin(ra),np.sin(dec)]
def nearest(df,ra,dec,radius_as):
    if df is None or len(df)==0: return np.nan,None
    # ra/dec col names vary; caller passes arrays
    return None,None
def match_nearest(ra,dec,tra,tdec,radius):
    if len(tra)==0: return np.nan,-1
    tr=cKDTree(unit(tra,tdec)); d,ii=tr.query(unit([ra],[dec]),k=1)
    sep=float(np.degrees(2*np.arcsin(min(1,d[0]/2)))*3600)
    return (sep,int(ii[0])) if sep<=radius else (sep,-1)

# dedupe tables (read-only)
sm=pd.read_csv("work/muse_smoothdwarfs/results/survivors.csv") if os.path.exists("work/muse_smoothdwarfs/results/survivors.csv") else pd.DataFrame()
sat=pd.read_csv("work/muse_satclumps/results/candidate_table_all.csv") if os.path.exists("work/muse_satclumps/results/candidate_table_all.csv") else pd.DataFrame()
rows=[]
for r in M.itertuples():
    d=dict(tid=r.tid,prog=int(r.prog),region_id=int(r.region_id),ra=float(r.ra),dec=float(r.dec),m158=float(r.m158),
           pixel_quant_pass=bool(r.pixel_quant_pass),visual_class=r.visual_class,pixel_pass=bool(r.pixel_pass),
           snr_r05=float(r.snr_r05),ratio=float(r.ratio_r011_r05),finite_frac=float(r.finite_frac),
           filt2=("" if pd.isna(r.filt2) else str(r.filt2)),snr2_r05=(float(r.snr2_r05) if pd.notna(r.snr2_r05) else np.nan),
           status=getattr(r,"status",""))
    if not r.pixel_pass:
        d.update(smoothdwarfs_sep=np.nan,satclumps_sep=np.nan,clusters_sep=np.nan,dedupe_flag="NOT APPLICABLE (pixel fail)",
                 skydex_10as="NOT APPLICABLE (pixel fail)",simbad_10as="NOT APPLICABLE (pixel fail)")
        rows.append(d); continue
    s1,i1=match_nearest(r.ra,r.dec,sm.ra.values,sm.dec.values,10.0) if len(sm) else (np.nan,-1)
    s2,i2=match_nearest(r.ra,r.dec,sat.ra.values,sat.dec.values,60.0) if len(sat) and "ra" in sat.columns else (np.nan,-1)
    cl_fn=f"work/muse_clusters/results/candidates3_{int(r.prog)}.csv"
    cl=pd.read_csv(cl_fn) if os.path.exists(cl_fn) else pd.DataFrame()
    s3,i3=match_nearest(r.ra,r.dec,cl.ra.values,cl.dec.values,60.0) if len(cl) and "ra" in cl.columns else (np.nan,-1)
    flags=[]
    if i1>=0: flags.append(f"smoothdwarfs survivor S? at {s1:.1f}as")
    if i2>=0: flags.append(f"satclumps candidate at {s2:.1f}as")
    if i3>=0: flags.append(f"clusters candidate at {s3:.1f}as")
    d.update(smoothdwarfs_sep=s1,satclumps_sep=s2,clusters_sep=s3,
             dedupe_flag=("; ".join(flags) if flags else "no match in smoothdwarfs(10as)/satclumps(60as)/clusters(60as)"),
             skydex_10as="pending",simbad_10as="pending")
    rows.append(d)
O=pd.DataFrame(rows)
# Skydex for passers
passers=O[O.pixel_pass]
log=[]
if len(passers):
    passers[["tid","ra","dec"]].rename(columns={"tid":"id"}).to_csv("work/muse_voiddwarfs/skydex_input.csv",index=False)
    cp=subprocess.run([".venv/bin/python","code/skydex/match.py","--csv","work/muse_voiddwarfs/skydex_input.csv","--ra-col","ra","--dec-col","dec","--id-col","id","--radius","10","--out","work/muse_voiddwarfs/skydex_matches.csv"],capture_output=True,text=True)
    log.append("Skydex match.py rc %s\n%s\n%s"%(cp.returncode,cp.stdout[-3000:],cp.stderr[-800:]))
    smap={}
    if os.path.exists("work/muse_voiddwarfs/skydex_matches.csv"):
        mm=pd.read_csv("work/muse_voiddwarfs/skydex_matches.csv")
        for _,x in mm.iterrows(): smap.setdefault(str(x.query),[]).append(f"{x.finding_id} at {x.sep_arcsec}as")
    for i in O.index[O.pixel_pass]:
        t=O.at[i,"tid"]; O.at[i,"skydex_10as"]="; ".join(smap.get(t,[])) if t in smap else "no match within 10 arcsec"
else:
    log.append("Skydex: no pixel passers; match not run (NOT APPLICABLE)")
# SIMBAD Harvard TAP, control first
UA={"User-Agent":"python-requests"}; QQ=chr(39)
def tap(q):
    try:
        rr=requests.post("https://simbad.harvard.edu/simbad/sim-tap/sync",data=dict(REQUEST="doQuery",LANG="ADQL",FORMAT="csv",QUERY=q),headers=UA,timeout=180)
        if rr.status_code!=200 or rr.text.lstrip().startswith("<"): return None,rr.status_code
        return pd.read_csv(io.StringIO(rr.text)),200
    except Exception as e: return None,str(e)
def sep_as(ra1,dec1,ra2,dec2):
    return 3600*np.hypot((np.asarray(ra1)-np.asarray(ra2))*np.cos(np.radians(np.asarray(dec2))),np.asarray(dec1)-np.asarray(dec2))
ctrl,st=tap("SELECT main_id, ra, dec, otype FROM basic WHERE main_id="+QQ+"NGC 6543"+QQ)
url_ok=ctrl is not None and len(ctrl)>0
log.append(("SIMBAD CONTROL OK via Harvard TAP: NGC 6543 -> %d row(s) %s (%s), queried 2026-12-13"%(len(ctrl),ctrl.main_id.iloc[0],ctrl.otype.iloc[0])) if url_ok else f"SIMBAD CONTROL FAILED status {st}: SIMBAD NOT CHECKED")
for i in O.index[O.pixel_pass]:
    if not url_ok:
        O.at[i,"simbad_10as"]="NOT CHECKED (control failed)"; continue
    r=O.loc[i]
    q="SELECT TOP 5 main_id, ra, dec, otype FROM basic WHERE 1=CONTAINS(POINT("+QQ+"ICRS"+QQ+",ra,dec),CIRCLE("+QQ+"ICRS"+QQ+",%r,%r,%r))"%(float(r.ra),float(r.dec),10/3600)
    d,st2=tap(q); time.sleep(0.3)
    if d is None: O.at[i,"simbad_10as"]=f"NOT CHECKED status {st2}"; log.append(f"{r.tid} SIMBAD NOT CHECKED {st2}"); continue
    O.at[i,"simbad_10as"]="; ".join("%s (%s, %.1fas)"%(a,b,c) for a,b,c in zip(d.main_id,d.otype,sep_as(r.ra,r.dec,d.ra.values,d.dec.values))) if len(d) else "no match within 10 arcsec"
    print(r.tid,O.at[i,"simbad_10as"],flush=True)
O.to_csv("work/muse_voiddwarfs/checked.csv",index=False)
open("work/muse_voiddwarfs/catalogue_log.txt","w").write("\n".join(log)+"\nNED: not checked. DESI: not checked for finalists (1084 photoz descriptive in 01 only).\n")
print(O[["tid","prog","region_id","pixel_pass","visual_class","dedupe_flag","skydex_10as","simbad_10as"]].to_string(index=False),flush=True)
print("\n".join(log),flush=True)
