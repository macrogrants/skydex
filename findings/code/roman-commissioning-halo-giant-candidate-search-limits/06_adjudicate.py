import os
for _k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_k]="1"
import numpy as np, pandas as pd
from scipy.spatial import cKDTree
def sph(ra,dec):
    r=np.radians(np.asarray(ra,float)); d=np.radians(np.asarray(dec,float)); return np.c_[np.cos(d)*np.cos(r),np.cos(d)*np.sin(r),np.sin(d)]
P=pd.read_csv("work/muse_halogiants/pixel_set_unique.csv",dtype={"prog":str})
V=pd.read_csv("work/muse_halogiants/pixel_verdicts.csv",dtype={"prog":str})
rows=[]
for prog,g in P.groupby("prog"):
    v=V[V.prog==prog]
    if not len(v): continue
    tree=cKDTree(sph(v.ra.values,v.dec.values)); dist,idx=tree.query(sph(g.ra.values,g.dec.values),k=1)
    gg=g.copy(); gg["pixel_pass"]=v.pixel_pass.values[idx]; gg["cid"]=v.cid.values[idx]; gg["cutout"]=v.cutout.values[idx]; gg["pix_sep"]=dist*206265
    rows.append(gg)
M=pd.concat(rows,ignore_index=True) if rows else P.copy()
# Skydex <2as from skydex_unique.txt: match.py prints 0-based query numbers (metalpoorstars A2)
sky_bad=set()
try:
    for ln in open("work/muse_halogiants/skydex_unique.txt").read().splitlines():
        parts=ln.split()
        if len(parts)>=2 and parts[0].isdigit():
            try: sep=float(parts[1])
            except Exception: continue
            if sep<2.0: sky_bad.add(int(parts[0]))
except FileNotFoundError:
    print("no skydex_unique.txt yet")
order=pd.read_csv("work/muse_halogiants/pixel_set_unique.csv",dtype={"prog":str})
key=lambda df: (df.ra.round(6).astype(str)+"_"+df.dec.round(6).astype(str)+df.prog.astype(str))
okeys=key(order); badkeys=set(okeys.iloc[sorted(sky_bad)]) if sky_bad else set()
M["skydex_bad2"]=key(M).isin(badkeys)
print("skydex_bad2 (0-based unique order):",sorted(sky_bad),"->",int(M.skydex_bad2.sum()))
def claim(r):
    if not bool(r.pixel_pass): return False,"pixel_fail"
    if r.gaia_tier=="TIER_G": pass
    elif r.gaia_tier=="TIER_P" and bool(r.tierP_eligible): pass
    else: return False,f"gaia_{r.gaia_tier}"
    if bool(getattr(r,"any_dedupe_overlap",False)): return False,"dedupe_overlap"
    if bool(r.skydex_bad2): return False,"skydex<2as"
    return True,""
res=M.apply(claim,axis=1); M["claimed"]=[x[0] for x in res]; M["claim_reject"]=[x[1] for x in res]
M.to_csv("work/muse_halogiants/adjudicated_pixel.csv",index=False)
print(M.groupby(["prog","pixel_pass"]).size().to_string() if len(M) else "empty")
print("CLAIMED (automated, before visual)",int(M.claimed.sum()))
print(M.groupby("claim_reject").size().to_string())
if M.claimed.any():
    cols=["prog","ra","dec","m_f158","_tier","gaia_tier","pixel_group","gaia_G","gaia_bp_rp","gaia_MG","gaia_plxsn","cid"]
    cols=[c for c in cols if c in M.columns]
    print(M[M.claimed][cols].to_string())
print("DONE06")
