import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# Catalogue disposition per pixel-checked Tier U passer (frozen): SIMBAD
# cone045+WR* local match <2as + 60as Dec-shifted control; Skydex match.py.
# Supplementary per-passer SIMBAD TAP cones (all otypes, NGC6543 control).
# Tier S passers: local-match aggregate only (diagnostic, no claims).
import subprocess, numpy as np, pandas as pd, requests, urllib.parse, io, datetime
from scipy.spatial import cKDTree
ROOT="the project root"; W=f"{ROOT}/work/muse_lmcwr"
print(datetime.datetime.now(datetime.timezone.utc).isoformat(),flush=True)
H={"User-Agent":"astro-catalog-client/1.0"}; EP="https://simbad.harvard.edu/simbad/sim-tap/sync"
def tap(q):
    url=EP+"?"+urllib.parse.urlencode({"request":"doQuery","lang":"ADQL","query":q,"format":"csv"})
    r=requests.get(url,headers=H,timeout=120)
    if r.status_code!=200: return pd.DataFrame()
    t=r.text.strip()
    if "QUERY_STATUS" in t and "ERROR" in t.split("QUERY_STATUS")[1][:200]: return pd.DataFrame()
    return pd.read_csv(io.StringIO(t)) if len(t.splitlines())>=2 else pd.DataFrame()
ctrl=tap("SELECT main_id, ra, dec, otype FROM basic WHERE main_id='NGC 6543'")
print("CONTROL NGC6543:",ctrl.to_string() if len(ctrl) else ctrl,flush=True)
assert len(ctrl) and "6543" in str(ctrl.main_id.iloc[0])
def cone_tap(ra,dec):
    return tap(f"SELECT TOP 50 main_id, ra, dec, otype, sp_type FROM basic WHERE 1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',{ra},{dec},{2/3600}))")
# local catalogue: cone045 (WR* corrected) + WR cone2, dedup
c1=pd.read_csv(f"{W}/simbad_cone045.csv"); c2=pd.read_csv(f"{W}/simbad_wr_cone2.csv")
cat=pd.concat([c1,c2],ignore_index=True).drop_duplicates(subset=["main_id","ra","dec"]).reset_index(drop=True)
print("local simbad catalogue rows",len(cat),cat.otype.value_counts().to_dict(),flush=True)
def local_match(ra,dec):
    pts=np.c_[cat.ra.values*np.cos(np.radians(cat.dec.values)),cat.dec.values]*3600
    q=np.array([ra*np.cos(np.radians(dec)),dec])*3600
    d,i=cKDTree(pts).query(q,k=1)
    if d<2.0:
        r=cat.iloc[i]; return float(d),str(r.main_id),str(r.otype),("" if pd.isna(r.get("sp_type")) else str(r.sp_type))
    return float(d),"","",""
P=pd.read_csv(f"{W}/passers_U.csv"); X=pd.read_csv(f"{W}/pixel_checks.csv")
P=P.reset_index(drop=True); P["idx"]=range(len(P))
M=P.merge(X,on="idx",how="left",suffixes=("","_px"))
rows=[]
for _,r in M.iterrows():
    sep,mid,ot,sp=local_match(float(r.ra),float(r.dec))
    ssep,smid,sot,ssp=local_match(float(r.ra),float(r.dec)+60/3600)
    a=cone_tap(float(r.ra),float(r.dec)); b=cone_tap(float(r.ra),float(r.dec)+60/3600)
    pix=bool(r.pixel_pass) if "pixel_pass" in r else False
    # disposition priority: pixel fail -> artefact; elif local WR* -> known WR; elif local emission -> other emission; elif local any -> other catalogued; elif TAP any -> other catalogued (TAP supplementary); else unmatched pixel-pass
    cov=str(r.coverage) if "coverage" in r and isinstance(r.coverage,str) else ""
    if cov=="no_1006_047_coverage": disp="no_1006_047_coverage_pixel_not_checked"
    elif not pix: disp="artefact_pixel_fail"
    elif ot=="WR*": disp="known_WR"
    elif ot in ("Be*","Em*","PN","HII"): disp="other_emission"
    elif ot: disp="other_catalogued"
    elif len(a)>0: disp="other_catalogued_TAP"
    else: disp="unmatched_pixel_pass"
    rows.append(dict(ra=r.ra,dec=r.dec,det=r.det,sid=r.sid,m_f158=r.m_f158,sigmin=r.sigmin,
        pixel_pass=pix,coverage=(str(r.coverage) if "coverage" in r else ""),adapted_latent_pass=(bool(r.adapted_latent_pass) if "adapted_latent_pass" in r else ""),
        local_sep_as=sep,local_id=mid,local_otype=ot,local_sp=sp,shift60_local_id=smid,shift60_local_otype=sot,
        tap_n=len(a),tap_ids=";".join(a.main_id.astype(str)) if len(a) else "",tap_otypes=";".join(a.otype.astype(str)) if len(a) else "",tap_shift60_n=len(b),
        disposition=disp))
    print(rows[-1]["ra"],rows[-1]["disposition"],mid,ot,"tap",len(a),flush=True)
D=pd.DataFrame(rows); D.to_csv(f"{W}/disposition.csv",index=False)
print(D.disposition.value_counts().to_dict(),flush=True)
# Skydex
D[["ra","dec"]].assign(id=[f"p{i}" for i in range(len(D))]).to_csv(f"{W}/skydex_input.csv",index=False)
out=subprocess.run([f"{ROOT}/.venv/bin/python",f"{ROOT}/code/skydex/match.py","--csv",f"{W}/skydex_input.csv"],capture_output=True,text=True)
open(f"{W}/skydex_matches.txt","w").write(out.stdout+"\n"+out.stderr)
print("skydex stdout head:",out.stdout[:1500],flush=True)
# Tier S aggregate local match (diagnostic)
S=pd.read_csv(f"{W}/passers_S.csv"); srows=[]
for _,r in S.iterrows():
    sep,mid,ot,sp=local_match(float(r.ra),float(r.dec))
    srows.append(dict(ra=r.ra,dec=r.dec,m_f158=r.m_f158,sat1=r.sat1,sat2=r.sat2,local_sep_as=sep,local_id=mid,local_otype=ot))
SD=pd.DataFrame(srows); SD.to_csv(f"{W}/disposition_S_aggregate.csv",index=False)
print("TierS local matches <2as:",int((SD.local_sep_as<2).sum()),"of",len(SD), SD.local_otype.value_counts().to_dict(),flush=True)
print("done disposition",flush=True)
