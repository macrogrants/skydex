import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
# Known-object checks: Skydex match.py + SIMBAD/NED TAP with must-return controls (RULES sec6).
import io, sys, glob, datetime, subprocess, requests, pandas as pd, numpy as np
rows=[]
for fn in [f"work/muse_redextended/results/pixel_{p}.csv" for p in ["1062","1084","1049"]]:
    D=pd.read_csv(fn)
    if len(D) and "pixel_class" in D:
        P=D[D.pixel_class.str.contains("pixel pass",na=False)]
        src="pixel_pass"
        if len(P)==0: P=D; src="pixel_all_ranked_fallback"
        P=P.copy(); P["pix_src"]=src; rows.append(P)
if rows: D=pd.concat(rows,ignore_index=True)
else:
    parts=[]
    for fn in sorted(glob.glob("work/muse_redextended/results/passers_*.csv")):
        d=pd.read_csv(fn); d=d[d.in_ranked==True] if "in_ranked" in d else d; parts.append(d)
    D=pd.concat(parts,ignore_index=True) if parts else pd.DataFrame(columns=["prog","ra","dec"])
print("known input rows",len(D), D.pix_src.unique().tolist() if "pix_src" in D else "passers",flush=True)
D.to_csv("work/muse_redextended/results/known_input.csv",index=False)
try:
    r=subprocess.run([".venv/bin/python","code/skydex/match.py","--csv","work/muse_redextended/results/known_input.csv","--radius","10","--out","work/muse_redextended/results/skydex_matches.csv"],capture_output=True,text=True,timeout=300)
    open("work/muse_redextended/results/skydex_match.log","w").write(r.stdout+"\n"+r.stderr)
    print("skydex rc",r.returncode,flush=True)
except Exception as e:
    open("work/muse_redextended/results/skydex_match.log","w").write(repr(e))
S=requests.Session(); S.headers["User-Agent"]="python-requests"
EP="https://simbad.harvard.edu/simbad/sim-tap/sync"; NED="https://ned.ipac.caltech.edu/tap/sync"; R=10/3600.0
def q(adql,ep,both=False):
    try:
        data=dict(REQUEST="doQuery",LANG="ADQL",FORMAT="csv",request="doQuery",lang="adql",format="csv",query=adql,QUERY=adql) if both else dict(request="doQuery",lang="adql",format="csv",query=adql)
        r=S.post(ep,data=data,timeout=60)
        if r.status_code==200 and not r.text.lstrip().startswith("<"): return pd.read_csv(io.StringIO(r.text))
    except Exception: pass
    return None
now=datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")
log=[f"queries {now} UTC input rows={len(D)}"]
c=q("SELECT main_id, ra, dec, otype, rvz_redshift FROM basic WHERE CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', 211.41, 2.05, 0.1)) = 1",EP)
sim_ok=c is not None and len(c)>0 and c.main_id.astype(str).str.contains("3C",regex=True).any()
log.append("SIMBAD control 3C273 cone r0.1deg: "+("PASS "+str(len(c))+" rows" if sim_ok else "FAILED"))
if not sim_ok:
    c2=q("SELECT main_id, ra, dec, rvz_redshift FROM basic WHERE rvz_redshift > 6.3 AND CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', 170.0062, 6.6901, 0.2)) = 1",EP)
    sim_ok=c2 is not None and len(c2)>0; log.append("SIMBAD fallback control ULAS region: "+("PASS "+str(len(c2))+" rows" if sim_ok else "FAILED"))
c=q("SELECT prefname, ra, dec, z, prefphytype FROM NEDTAP.objdir WHERE CONTAINS(POINT('J2000', ra, dec), CIRCLE('J2000', 54.407, -37.225, 0.1)) = 1",NED,both=True)
ned_ok=c is not None and len(c)>0
log.append("NED control NGC1316 cone r0.1deg: "+("PASS "+str(len(c))+" rows "+";".join(c.prefname.astype(str).head(3)) if ned_ok else "FAILED"))
if not ned_ok:
    c2=q("SELECT prefname, ra, dec, z FROM NEDTAP.objdir WHERE z > 6.3 AND CONTAINS(POINT('J2000', ra, dec), CIRCLE('J2000', 170.0062, 6.6901, 0.2)) = 1",NED,both=True)
    ned_ok=c2 is not None and len(c2)>0; log.append("NED fallback control ULAS region: "+("PASS "+str(len(c2))+" rows" if ned_ok else "FAILED"))
out=[]
for i,r in D.iterrows():
    rec=dict(prog=r.get("prog",""),ra=r.ra,dec=r.dec,pix_src=r.get("pix_src",""),pixel_class=r.get("pixel_class",""))
    if sim_ok:
        d=q(f"SELECT main_id, ra, dec, otype, rvz_redshift FROM basic WHERE CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', {r.ra}, {r.dec}, {R})) = 1",EP)
        if d is None: rec.update(simbad="NOT CHECKED (query failed)",simbad_id="",simbad_sep="")
        elif len(d)==0: rec.update(simbad="no match within 10 arcsec",simbad_id="",simbad_sep="")
        else:
            sep=np.hypot((d.ra-r.ra)*np.cos(np.deg2rad(r.dec)),d.dec-r.dec)*3600; j=int(np.argmin(sep))
            rec.update(simbad=f"{d.main_id.iloc[j]} type={d.otype.iloc[j]} z={d.rvz_redshift.iloc[j]}",simbad_id=d.main_id.iloc[j],simbad_sep=float(sep.iloc[j]))
    else: rec.update(simbad="NOT CHECKED (control failed)",simbad_id="",simbad_sep="")
    if ned_ok:
        d=q(f"SELECT prefname, ra, dec, z, prefphytype FROM NEDTAP.objdir WHERE CONTAINS(POINT('J2000', ra, dec), CIRCLE('J2000', {r.ra}, {r.dec}, {R})) = 1",NED,both=True)
        if d is None: rec.update(ned="NOT CHECKED (query failed)",ned_id="",ned_sep="")
        elif len(d)==0: rec.update(ned="no match within 10 arcsec",ned_id="",ned_sep="")
        else:
            sep=np.hypot((d.ra-r.ra)*np.cos(np.deg2rad(r.dec)),d.dec-r.dec)*3600; j=int(np.argmin(sep))
            rec.update(ned=f"{d.prefname.iloc[j]} type={d.prefphytype.iloc[j]} z={d.z.iloc[j]}",ned_id=d.prefname.iloc[j],ned_sep=float(sep.iloc[j]))
    else: rec.update(ned="NOT CHECKED (control failed)",ned_id="",ned_sep="")
    out.append(rec); log.append(f"{r.ra:.5f},{r.dec:.5f} SIMBAD {rec['simbad']} | NED {rec['ned']}")
pd.DataFrame(out).to_csv("work/muse_redextended/results/known_matches.csv",index=False)
open("work/muse_redextended/results/known_log.txt","w").write("\n".join(log)+"\n")
print("\n".join(log))
