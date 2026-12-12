import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# Per-passer catalogue checks with controls: SIMBAD 2-arcsec cones at the passer
# position and at a +60 arcsec Dec-shifted control position (chance-match control),
# plus Skydex index matches via code/skydex/match.py. Must-return control first.
import requests, urllib.parse, io, datetime, subprocess, numpy as np, pandas as pd
W="work/muse_lmcbe"; ROOT="the project root"
H={"User-Agent":"astro-catalog-client/1.0"}; EP="https://simbad.harvard.edu/simbad/sim-tap/sync"
def tap(q):
    url=EP+"?"+urllib.parse.urlencode({"request":"doQuery","lang":"ADQL","query":q,"format":"csv"})
    r=requests.get(url,headers=H,timeout=120)
    if r.status_code!=200: return pd.DataFrame()
    t=r.text.strip(); return pd.read_csv(io.StringIO(t)) if len(t.splitlines())>=2 else pd.DataFrame()
def cone(ra,dec):
    return tap(f"SELECT TOP 50 main_id, ra, dec, otype, sp_type FROM basic WHERE 1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',{ra},{dec},{2/3600}))")
print(datetime.datetime.now(datetime.timezone.utc).isoformat())
ctrl=tap("SELECT main_id, ra, dec, otype FROM basic WHERE main_id='NGC 6543'")
print("CONTROL NGC6543:",ctrl.to_string() if len(ctrl) else ctrl,flush=True)
assert len(ctrl) and "6543" in str(ctrl.main_id.iloc[0])
P=pd.read_csv(f"{W}/passers.csv"); print("passers",len(P),flush=True)
# Frozen contingency subset (same as 05_pixel.py): top-60 by min IR significance.
if len(P)>60:
    import numpy as _np
    P["sigmin"]=_np.minimum((P.c158_213+0.45)/P.ec158_213,(P.c158_184+0.22)/P.ec158_184)
    P=P.sort_values("sigmin",ascending=False).head(60)
    print("known checks on top-60 pixel-checked subset",flush=True)
rows=[]
for i,r in P.iterrows():
    a=cone(r.ra,r.dec); b=cone(r.ra,r.dec+60/3600)
    rows.append(dict(ra=r.ra,dec=r.dec,simbad_n=len(a),simbad_ids=";".join(a.main_id.astype(str)) if len(a) else "",
        simbad_otypes=";".join(a.otype.astype(str)) if len(a) else "",shift60_n=len(b)))
    print(i,"n=",len(a),"shift=",len(b),flush=True)
K=pd.DataFrame(rows); K.to_csv(f"{W}/known_checks.csv",index=False)
if len(P):
    P[["ra","dec"]].assign(id=[f"p{i}" for i in range(len(P))]).to_csv(f"{W}/skydex_input.csv",index=False)
    out=subprocess.run([f"{ROOT}/.venv/bin/python",f"{ROOT}/code/skydex/match.py","--csv",f"{W}/skydex_input.csv"],capture_output=True,text=True)
    open(f"{W}/skydex_matches.txt","w").write(out.stdout+"\n"+out.stderr)
    print(out.stdout[:3000],flush=True)
print("done known checks")
