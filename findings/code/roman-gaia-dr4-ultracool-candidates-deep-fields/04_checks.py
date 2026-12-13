import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# SIMBAD + NED cones (Antennae control first) + Skydex match.py (existing index only, no rebuild).
# Adapted from muse_mergers/03_checks.py + coverage.py NED/SIMBAD patterns. UA sky-gaiadr4ucool/1.0, serial, read-only.
# usage: 07_checks.py <csv with label,ra,dec> [radius_arcsec]
import sys, io, time, subprocess, datetime, warnings
warnings.simplefilter("ignore")
import pandas as pd, requests
UA={"User-Agent":"sky-gaiadr4ucool/1.0"}
def utc(): return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
logf=open("work/muse_gaiadr4ucool/results/checks_log.txt","a")
def logmsg(s):
    line=f"{utc()} {s}"; print(line,flush=True); logf.write(line+"\n"); logf.flush()

def tap_post(url,q,timeout=120):
    t0=time.time(); logmsg(f"TAP POST url={url} timeout={timeout} q={q[:220]}")
    try:
        r=requests.post(url,data=dict(REQUEST="doQuery",LANG="ADQL",FORMAT="csv",QUERY=q),headers=UA,timeout=timeout)
        logmsg(f" -> HTTP {r.status_code} bytes={len(r.content)} elapsed={time.time()-t0:.1f}s")
        if r.status_code!=200 or r.text.lstrip().startswith("<"):
            return None,r.status_code
        return pd.read_csv(io.StringIO(r.text)),200
    except Exception as e:
        logmsg(f" -> EXCEPTION {e!r}"); return None,type(e).__name__

cand=pd.read_csv(sys.argv[1]); rad=float(sys.argv[2]) if len(sys.argv)>2 else 10.0
# Antennae control: NGC 4038/4039 field RA 180.48 Dec -18.52, 60 arcsec cone must return rows in each service
ANT=(180.48,-18.52)
simbad_urls=["https://simbad.harvard.edu/simbad/sim-tap/sync","https://simbad.cds.unistra.fr/simbad/sim-tap/sync"]
def simbad_cone(url,ra,dec,r):
    q="SELECT main_id, ra, dec, otype FROM basic WHERE CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',%.6f,%.6f,%.6f))=1"%(ra,dec,r/3600)
    return tap_post(url,q)
def ned_cone(ra,dec,r):
    url="https://ned.ipac.caltech.edu/tap"
    q="SELECT prefname, ra, dec, prefphytype, z FROM NEDTAP.objdir WHERE 1=CONTAINS(POINT('J2000',ra,dec),CIRCLE('J2000',%.6f,%.6f,%.6f))"%(ra,dec,r/3600)
    return tap_post(url,q)

s_ok=None
for u in simbad_urls:
    df,st=simbad_cone(u,ANT[0],ANT[1],60)
    if df is not None and len(df)>0: s_ok=u; logmsg(f"SIMBAD CONTROL OK via {u}: {len(df)} rows first={df.main_id.iloc[0]}"); break
    logmsg(f"SIMBAD control via {u}: status={st} rows={0 if df is None else len(df)}")
if not s_ok: logmsg("SIMBAD CONTROL FAILED => SIMBAD NOT CHECKED (dated "+utc()+")")
n_ok=False
df,st=ned_cone(ANT[0],ANT[1],60)
if df is not None and len(df)>0: n_ok=True; logmsg(f"NED CONTROL OK: {len(df)} rows first={df.prefname.iloc[0]}")
else: logmsg(f"NED CONTROL FAILED status={st} => NED NOT CHECKED (dated {utc()})")

rows=[]
for r in cand.itertuples():
    lab=getattr(r,"label",getattr(r,"code",str(r.Index)))
    ra=float(r.ra); dec=float(r.dec); out=dict(label=lab,ra=ra,dec=dec)
    if s_ok:
        d,st=simbad_cone(s_ok,ra,dec,rad); time.sleep(0.5)
        out["simbad_n"]=-1 if d is None else len(d); out["simbad_names"]="NOT CHECKED" if d is None else " | ".join("%s(%s)"%(a,b) for a,b in zip(d.main_id,d.otype))[:600]
    else: out["simbad_n"]=-1; out["simbad_names"]="NOT CHECKED"
    if n_ok:
        d,st=ned_cone(ra,dec,rad); time.sleep(0.5)
        out["ned_n"]=-1 if d is None else len(d); out["ned_names"]="NOT CHECKED" if d is None else " | ".join("%s(%s)"%(a,b) for a,b in zip(d.prefname,d.prefphytype))[:600]
    else: out["ned_n"]=-1; out["ned_names"]="NOT CHECKED"
    rows.append(out); logmsg(f"{lab} simbad_n={out['simbad_n']} ned_n={out['ned_n']}")
pd.DataFrame(rows).to_csv("work/muse_gaiadr4ucool/results/simbad_ned_matches.csv",index=False)

cand[["label","ra","dec"]].to_csv("work/muse_gaiadr4ucool/results/skydex_input.csv",index=False)
cp=subprocess.run([".venv/bin/python","code/skydex/match.py","--csv","work/muse_gaiadr4ucool/results/skydex_input.csv","--ra-col","ra","--dec-col","dec","--id-col","label","--radius",str(rad),"--out","work/muse_gaiadr4ucool/results/skydex_matches.csv"],capture_output=True,text=True)
logmsg("SKYDEX match.py stdout/stderr:\n"+cp.stdout+"\n"+cp.stderr)
try:
    ver=open("work/skydex_index/VERSION.txt").read().split("\n")[0]; logmsg("SKYDEX index VERSION: "+ver)
except Exception as e: logmsg(f"SKYDEX VERSION unreadable {e!r}")
logmsg("CHECKS_DONE")
