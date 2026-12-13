import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# Fresh SIMBAD (Harvard mirror, fallback cfa) + NED + VizieR TAP 2arcsec cones
# for every finalist, canary-checked. ESA SIMBAD TAP from this host may be
# unavailable: the Harvard Simon? mirror is tried first and, failing that,
# the verdict is recorded NOT_CHECKED (never inferred from empties).
# Skydex match.py is run separately (04).
import io, time, datetime, subprocess, sys
import numpy as np, pandas as pd, requests
os.makedirs("work/muse_romanredorphan/cones",exist_ok=True)
HDR={"User-Agent":"sky-romanredorphan/1.0 public-data read-only TAP"}
Q=chr(39); LOG=open("work/muse_romanredorphan/cones_log.txt","a")
def lm(m):
    s="["+datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")+"] "+m
    print(s,flush=True); LOG.write(s+"\n"); LOG.flush()
def tap(url,name,adql,tries=2,timeout=120):
    open(f"work/muse_romanredorphan/cones/{name}.adql.txt","w").write(adql+"\n")
    last="not attempted"
    for a in range(tries):
        try:
            r=requests.post(url,data={"REQUEST":"doQuery","LANG":"ADQL","FORMAT":"csv","QUERY":adql},headers=HDR,timeout=timeout)
            if r.status_code!=200 or r.text.lstrip().startswith("<"):
                last=f"HTTP {r.status_code} head={r.text[:200]!r}"; lm(f"{name} att{a+1} {last}"); time.sleep(3); continue
            df=pd.read_csv(io.StringIO(r.text)) if r.text.strip() else pd.DataFrame()
            df.to_csv(f"work/muse_romanredorphan/cones/{name}.csv",index=False)
            lm(f"{name} OK n={len(df)}"); return df
        except Exception as e:
            last=f"{type(e).__name__}: {e}"; lm(f"{name} att{a+1} FAIL {last}"); time.sleep(3)
    lm(f"{name} UNAVAILABLE :: {last}"); return None
SIMS=["https://simbad.harvard.edu/simbad/sim-tap/sync","https://simbad.cfa.harvard.edu/simbad/sim-tap/sync"]
NED="https://ned.ipac.caltech.edu/tap/sync"
VIZ="https://tapvizier.cds.unistra.fr/TAPVizieR/tap/sync"
def sim_cone(name,ra,dec,rad_as,url):
    adql="SELECT TOP 5 main_id, otype, ra, dec FROM basic WHERE CONTAINS(POINT("+Q+"ICRS"+Q+", ra, dec), CIRCLE("+Q+"ICRS"+Q+", %.6f, %.6f, %.6f)) = 1"%(ra,dec,rad_as/3600)
    return tap(url,name,adql)
def ned_cone(name,ra,dec):
    adql="SELECT TOP 5 prefname, ra, dec, prefphytype, z FROM NEDTAP.objdir WHERE CONTAINS(POINT("+Q+"J2000"+Q+", ra, dec), CIRCLE("+Q+"J2000"+Q+", %.6f, %.6f, %.6f)) = 1"%(ra,dec,2.0/3600)
    return tap(NED,name,adql)
def viz_cone(name,ra,dec):
    # 2MASS all-sky point source catalogue II/246/out via VizieR TAP
    adql="SELECT TOP 5 \"2MASS\", ra, dec, jmag, hmag, kmag FROM \"II/246/out\" WHERE CONTAINS(POINT("+Q+"ICRS"+Q+", ra, dec), CIRCLE("+Q+"ICRS"+Q+", %.6f, %.6f, %.6f)) = 1"%(ra,dec,2.0/3600)
    return tap(VIZ,name,adql)
# canaries
sim_url=None; sim_ok=False
for u in SIMS:
    host=u.split("/")[2].replace(".","_")
    d=sim_cone("simbad_canary_"+host,52.725,-52.39,600,u)
    if d is not None and len(d)>0: sim_url=u; sim_ok=True; break
lm(f"SIMBAD CANARY pass={sim_ok} url={sim_url}")
nd=tap(NED,"ned_canary_ngc1316","SELECT TOP 5 prefname, ra, dec FROM NEDTAP.objdir WHERE CONTAINS(POINT("+Q+"J2000"+Q+", ra, dec), CIRCLE("+Q+"J2000"+Q+", 50.673800, -37.208200, 0.010000)) = 1")
ned_ok=bool(nd is not None and len(nd)>0 and nd.prefname.astype(str).str.contains("NGC 1316").any())
lm(f"NED CANARY pass={ned_ok}")
vd=tap(VIZ,"vizier_canary_sirius","SELECT TOP 5 \"2MASS\", ra, dec, jmag FROM \"II/246/out\" WHERE CONTAINS(POINT("+Q+"ICRS"+Q+", ra, dec), CIRCLE("+Q+"ICRS"+Q+", 101.287000, -16.716000, 0.100000)) = 1")
viz_ok=bool(vd is not None and len(vd)>0)
lm(f"VIZIER CANARY pass={viz_ok} n={None if vd is None else len(vd)}")
# ESA SIMBAD TAP attempt recorded honestly (one canary try)
ed=tap("https://gea.esac.esa.int/tap-server/tap/sync","simbad_esa_tap_canary_try",
       "SELECT TOP 5 main_id, otype, ra, dec FROM basic WHERE CONTAINS(POINT("+Q+"ICRS"+Q+", ra, dec), CIRCLE("+Q+"ICRS"+Q+", 52.725000, -52.390000, 0.166667)) = 1",tries=1)
lm(f"ESA-SIMBAD-TAP canary try n={None if ed is None else len(ed)} (recorded; Harvard mirror is the SIMBAD path if ok)")

F=pd.read_csv("work/muse_romanredorphan/finalists.csv",dtype={"fid_str":str})
rows=[]
for i,r in F.iterrows():
    sid=str(r.fid_str); ra=float(r.ra); dec=float(r.dec)
    if sim_ok:
        sdf=sim_cone("simbad_"+sid.replace("/","_"),ra,dec,2.0,sim_url)
        sverd="NOT_CHECKED (SIMBAD query failed)" if sdf is None else ("pass (no SIMBAD<2as)" if len(sdf)==0 else "HIT: "+" ".join(sdf.main_id.astype(str))+" ("+" ".join(sdf.otype.astype(str))+")")
        sn= None if sdf is None else len(sdf)
    else:
        sverd="NOT_CHECKED (SIMBAD canary failed)"; sn=None
    if ned_ok:
        ndf=ned_cone("ned_"+sid.replace("/","_"),ra,dec)
        nverd="NOT_CHECKED (NED query failed)" if ndf is None else ("pass (no NED<2as)" if len(ndf)==0 else "HIT: "+" ".join(ndf.prefname.astype(str)))
        nn=None if ndf is None else len(ndf)
    else:
        nverd="NOT_CHECKED (NED canary failed)"; nn=None
    if viz_ok:
        vdf=viz_cone("vizier_"+sid.replace("/","_"),ra,dec)
        vverd="NOT_CHECKED (VizieR query failed)" if vdf is None else ("pass (no 2MASS<2as)" if len(vdf)==0 else "HIT: "+" ".join(vdf["2MASS"].astype(str)))
        vn=None if vdf is None else len(vdf)
    else:
        vverd="NOT_CHECKED (VizieR canary failed)"; vn=None
    rows.append(dict(fid_str=sid,simbad_n=sn,simbad_verdict=sverd,ned_n=nn,ned_verdict=nverd,vizier_n=vn,vizier_verdict=vverd))
    lm(f"{sid} simbad={sverd} | ned={nverd} | vizier={vverd}"); time.sleep(0.4)
pd.DataFrame(rows).to_csv("work/muse_romanredorphan/cone_disposition.csv",index=False)
lm(f"CONES DONE canary sim={sim_ok} ned={ned_ok} viz={viz_ok} n={len(rows)}")
print("CONES DONE")
