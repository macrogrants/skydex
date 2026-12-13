import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
# Separation-aware SIMBAD/NED cones (5 arcsec) for quantitative compact
# candidates that passed visual inspection, continuing 03_known.py counts.
# Controls re-run first (SIMBAD Abell 3128 cone, NED NGC 1316 cone).
import io, time, warnings
warnings.simplefilter("ignore")
import numpy as np, pandas as pd, requests
UA={"User-Agent":"sky-research-client/1.0 (public-data research; read-only)"}
def tap(url,q):
    try:
        r=requests.post(url,data=dict(REQUEST="doQuery",LANG="ADQL",FORMAT="csv",QUERY=q),headers=UA,timeout=180)
        if r.status_code!=200 or r.text.lstrip().startswith("<"): return None
        return pd.read_csv(io.StringIO(r.text)) if r.text.strip() else pd.DataFrame()
    except Exception: return None
SIMURL="https://simbad.harvard.edu/simbad/sim-tap/sync"
def sim_cone(ra,dec,rad):
    q="SELECT main_id, ra, dec, otype FROM basic WHERE CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', %.6f, %.6f, %.3f)) = 1"%(ra,dec,rad/3600)
    return tap(SIMURL,q)
def ned_cone(ra,dec,rad):
    q="SELECT prefname, ra, dec, prefphytype, z FROM NEDTAP.objdir WHERE CONTAINS(POINT('J2000', ra, dec), CIRCLE('J2000', %.6f, %.6f, %.4f)) = 1"%(ra,dec,rad/3600)
    return tap("https://ned.ipac.caltech.edu/tap/sync",q)
def sep(ra1,dec1,ra2,dec2):
    return float(np.hypot((ra1-ra2)*np.cos(np.deg2rad(dec1))*3600,(dec1-dec2)*3600))
# controls
sc=sim_cone(52.725,-52.39,600); print("SIMBAD control rows", 0 if sc is None else len(sc), flush=True)
nc=ned_cone(50.6738,-37.2082,36); print("NED control", "NOT CHECKED" if nc is None else ("OK NGC1316" if nc.prefname.astype(str).str.contains("NGC 1316").any() else "FAILED"), flush=True)
px=[]
for prog in ("1049","1062","1084"):
    d=pd.read_csv(f"work/muse_sizeoutliers/results/pixel_{prog}.csv"); px.append(d)
px=pd.concat(px,ignore_index=True)
cand=px[px.pixel_class.str.contains("candidate")].copy()
ovr=pd.read_csv("work/muse_sizeoutliers/results/visual_overrides.csv")
rej=[(float(r.ra),float(r.dec)) for _,r in ovr.iterrows() if "rejected" in str(r.visual_verdict)]
keep=[]
for _,r in cand.iterrows():
    if any(abs(float(r.ra)-a)<1e-3 and abs(float(r.dec)-b)<1e-3 for a,b in rej): continue
    keep.append(r)
cand=pd.DataFrame(keep); print("visual-pass quantitative candidates",len(cand),flush=True)
rows=[]
for _,r in cand.iterrows():
    ra,dec=float(r.ra),float(r.dec); rec=dict(prog=str(r.prog),tail=r["tail"],ra=ra,dec=dec)
    d=sim_cone(ra,dec,5); time.sleep(0.3)
    if d is None or len(d)==0: rec.update(sim_n=0,sim_closest="")
    else:
        seps=[sep(ra,dec,float(a),float(b)) for a,b in zip(d.ra,d.dec)]; j=int(np.argmin(seps))
        rec.update(sim_n=len(d),sim_closest=f"{d.main_id.iloc[j]}({d.otype.iloc[j]})@{seps[j]:.2f}arcsec")
    d=ned_cone(ra,dec,5); time.sleep(0.3)
    if d is None or len(d)==0: rec.update(ned_n=0,ned_closest="")
    else:
        seps=[sep(ra,dec,float(a),float(b)) for a,b in zip(d.ra,d.dec)]; j=int(np.argmin(seps))
        rec.update(ned_n=len(d),ned_closest=f"{d.prefname.iloc[j]}({d.prefphytype.iloc[j]},z={d.z.iloc[j]})@{seps[j]:.2f}arcsec")
    rows.append(rec); print(rec,flush=True)
pd.DataFrame(rows).to_csv("work/muse_sizeoutliers/results/cand_known_sep.csv",index=False)
print("done",len(rows))
