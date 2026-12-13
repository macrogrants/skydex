import os
for _k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_k]="1"
import numpy as np, pandas as pd, json, re
P=pd.read_csv("work/muse_metalpoorstars/pixel_set_unique.csv",dtype={"prog":str})
V=pd.read_csv("work/muse_metalpoorstars/pixel_verdicts.csv",dtype={"prog":str})
# merge by nearest position within prog
from scipy.spatial import cKDTree
def sph(ra,dec):
    r=np.radians(np.asarray(ra,float)); d=np.radians(np.asarray(dec,float)); return np.c_[np.cos(d)*np.cos(r),np.cos(d)*np.sin(r),np.sin(d)]
rows=[]
for prog,g in P.groupby("prog"):
    v=V[V.prog==prog]
    if not len(v): continue
    tree=cKDTree(sph(v.ra.values,v.dec.values)); dist,idx=tree.query(sph(g.ra.values,g.dec.values),k=1)
    gg=g.copy(); gg["pixel_pass"]=v.pixel_pass.values[idx]; gg["cid"]=v.cid.values[idx]; gg["cutout"]=v.cutout.values[idx]
    gg["pix_sep"]=dist*206265; rows.append(gg)
M=pd.concat(rows,ignore_index=True)
# skydex matches <2 arcsec for unique set (match.py --csv output saved, query numbers are 1-based rows of pixel_set_unique.csv)
sky_bad=set()
try:
    lines=open("work/muse_metalpoorstars/skydex_unique.txt").read().splitlines()
    for ln in lines:
        parts=ln.split()
        if len(parts)>=2 and parts[0].isdigit():
            try: sep=float(parts[1])
            except Exception: continue
            if sep<2.0: sky_bad.add(int(parts[0]))  # match.py prints 0-based query numbers
except FileNotFoundError:
    print("no skydex_unique.txt yet")
print("skydex <2as query indices (0-based in unique file order):",sorted(sky_bad))
M["skydex_bad2"]=False
# match.py csv order = file order of pixel_set_unique.csv as written (reset_index order). M may be regrouped by prog; use ra/dec key instead via saved order list
order=pd.read_csv("work/muse_metalpoorstars/pixel_set_unique.csv",dtype={"prog":str})
key=lambda df: (df.ra.round(6).astype(str)+"_"+df.dec.round(6).astype(str)+df.prog.astype(str))
okeys=key(order); badkeys=set(okeys.iloc[sorted(sky_bad)]) if sky_bad else set()
M["skydex_bad2"]=key(M).isin(badkeys)
def claim(r):
    if not bool(r.pixel_pass): return False,"pixel_fail"
    if r.gaia_tier=="SUPPORTED": pass
    elif r.gaia_tier=="INCONCLUSIVE" and not np.isfinite(r.gaia_G) and r.m_f158>=22.3: pass  # Amendment A2
    else: return False,f"gaia_{r.gaia_tier}"
    if r._tier not in ("A","B"): return False,"tierC"
    if bool(r.bc_prim_overlap): return False,"bc_prim_overlap"
    if bool(r.bc_point_overlap): return False,"bc_point_overlap"
    if bool(r.skydex_bad2): return False,"skydex<2as"
    return True,""
res=M.apply(claim,axis=1); M["claimed"]=[x[0] for x in res]; M["claim_reject"]=[x[1] for x in res]
M.to_csv("work/muse_metalpoorstars/adjudicated_pixel.csv",index=False)
print(M.groupby(["prog","pixel_pass"]).size().to_string())
print("CLAIMED",int(M.claimed.sum()))
print(M[M.claimed].groupby(["prog","pixel_group","gaia_tier"]).size().to_string() if M.claimed.any() else "none claimed")
print(M.groupby("claim_reject").size().to_string())
if M.claimed.any():
    cols=["prog","ra","dec","m_f158","_tier","gaia_tier","pixel_group","gaia_G","gaia_bp_rp","gaia_MG","gaia_plx","gaia_pm_tot","cid"]
    cols=[c for c in cols if c in M.columns]
    print(M[M.claimed][cols].to_string())
print("DONE06")
