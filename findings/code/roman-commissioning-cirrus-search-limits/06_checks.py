import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
import io, time, subprocess, sys, numpy as np, pandas as pd, requests
UA={"User-Agent":"sky-research-client/1.0 (public-data research; read-only)"}
SIM="https://simbad.harvard.edu/simbad/sim-tap/sync"; NED="https://ned.ipac.caltech.edu/tap/sync"
log=[]
def tap(url,q):
    try:
        r=requests.post(url,data=dict(REQUEST="doQuery",LANG="ADQL",FORMAT="csv",QUERY=q),headers=UA,timeout=180)
        if r.status_code!=200 or r.text.lstrip().startswith("<"): return None,f"HTTP {r.status_code}"
        t=r.text.strip(); return (pd.read_csv(io.StringIO(t)) if t else pd.DataFrame()),200
    except Exception as e: return None,type(e).__name__+": "+str(e)[:120]
def sep_as(ra,dec,a,b): return float(np.hypot((a-ra)*np.cos(np.radians(dec)),b-dec)*3600)
controls={}
for name,url,q in [
 ("SIMBAD",SIM,"SELECT main_id, ra, dec, otype FROM basic WHERE CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', 52.7347, -52.4720, 0.1667)) = 1"),
 ("NED",NED,"SELECT prefname, ra, dec, prefphytype FROM NEDTAP.objdir WHERE CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', 52.7347, -52.4720, 0.1667)) = 1")]:
    d,st=tap(url,q); time.sleep(0.5); ok=d is not None and len(d)>0; controls[name]=ok
    log.append(f"{name} control Abell3128 600as cone: {'OK '+str(len(d))+' rows' if ok else 'FAILED status '+str(st)+' -> NOT CHECKED'}")
    print(log[-1],flush=True)
pix=pd.read_csv("work/muse_cirrus/results/pixel_classifications.csv")
cand=pix[(pix.class_op=="CIR")&(pix.C1_pass==True)].copy()
sf_path="work/muse_cirrus/results/second_filter.csv"
if os.path.exists(sf_path) and len(cand):
    sf=pd.read_csv(sf_path); cand=cand.merge(sf[["sid","second_sn_max","colour_2minus158","C5_pass"]],on="sid",how="left"); cand["C5_pass"]=cand["C5_pass"].fillna(False)
else:
    cand["second_sn_max"]=np.nan; cand["colour_2minus158"]=np.nan; cand["C5_pass"]=False
final=cand[cand.C5_pass==True].copy() if len(cand) else cand
rows=[]
targets=pd.concat([final.assign(stage="final"),cand[~cand.sid.isin(final.sid)].assign(stage="provisional_C5fail")]) if len(cand) else cand
for _,r in targets.iterrows():
    rad=60.0; rec=dict(sid=r.sid,stage=r.stage,prog=r.prog,ra=float(r.ra),dec=float(r.dec),cone_arcsec=rad)
    for name,url,qfmt in [("simbad",SIM,"SELECT TOP 20 main_id, ra, dec, otype FROM basic WHERE CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', %.6f, %.6f, %.6f)) = 1"),
                          ("ned",NED,"SELECT TOP 20 prefname, ra, dec, prefphytype FROM NEDTAP.objdir WHERE CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', %.6f, %.6f, %.6f)) = 1")]:
        if not controls.get("SIMBAD" if name=="simbad" else "NED"):
            rec[name]="NOT CHECKED (control failed)"; continue
        d,st=tap(url,qfmt%(float(r.ra),float(r.dec),rad/3600)); time.sleep(0.5)
        if d is None: rec[name]=f"NOT CHECKED status {st}"
        elif len(d)==0: rec[name]=f"no rows within {rad:.0f}arcsec"
        else:
            idcol="main_id" if name=="simbad" else "prefname"; tycol="otype" if name=="simbad" else "prefphytype"
            ss=[sep_as(float(r.ra),float(r.dec),float(a),float(b)) for a,b in zip(d.ra,d.dec)]; j=int(np.argmin(ss))
            rec[name]=f"nearest {d[idcol].iloc[j]} ({d[tycol].iloc[j]}) at {ss[j]:.1f}arcsec; n={len(d)}"
    # IRAS/cirrus region check: SIMBAD 300as cone, types listed verbatim
    if controls.get("SIMBAD"):
        d,st=tap(SIM,"SELECT TOP 20 main_id, ra, dec, otype FROM basic WHERE CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', %.6f, %.6f, %.6f)) = 1"%(float(r.ra),float(r.dec),300/3600)); time.sleep(0.5)
        if d is None: rec["simbad_300as"]=f"NOT CHECKED status {st}"
        elif len(d)==0: rec["simbad_300as"]="no rows within 300arcsec"
        else:
            ss=[sep_as(float(r.ra),float(r.dec),float(a),float(b)) for a,b in zip(d.ra,d.dec)]; order=np.argsort(ss)[:5]
            rec["simbad_300as"]="; ".join(f"{d.main_id.iloc[j]} ({d.otype.iloc[j]}) {ss[j]:.0f}as" for j in order)
    else: rec["simbad_300as"]="NOT CHECKED (control failed)"
    rows.append(rec); print(rec,flush=True)
pd.DataFrame(rows).to_csv("work/muse_cirrus/results/known_checks.csv",index=False)
# Skydex on ALL survivors>=6 radius 60
surv_out="work/muse_cirrus/results/skydex_matches60.csv"
res=subprocess.run([".venv/bin/python","code/skydex/match.py","--csv","work/muse_cirrus/results/survivors.csv","--ra-col","ra","--dec-col","dec","--radius","60","--out",surv_out],capture_output=True,text=True)
open("work/muse_cirrus/results/skydex_match_log.txt","w").write(res.stdout+res.stderr)
log.append("Skydex match.py radius 60as on all survivors>=6: see skydex_match_log.txt")
open("work/muse_cirrus/results/known_log.txt","w").write("\n".join(log))
print("\n".join(log)); print("final candidates (pre-novelty)",len(final))
