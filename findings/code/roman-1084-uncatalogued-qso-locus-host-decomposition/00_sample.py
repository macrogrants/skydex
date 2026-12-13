import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import numpy as np, pandas as pd, glob
BASE="the project root"
D=pd.read_csv(f"{BASE}/work/muse_qsolocus/results/dispositioned_pixel_sample.csv",dtype={"prog":str})
def grp(d):
    if d.startswith("uncatalogued candidate"): return "TARGET"
    if d.startswith("known QSO"): return "QSO_POS"
    if d.startswith("known galaxy"): return "GAL_POS"
    if d.startswith("star ("): return "STAR_POS"
    return ""
D["group"]=D.disposition.astype(str).map(grp)
S=D[D.group!=""].copy()
# cid as in qsolocus 03_pixel: prog_cell_orig_i ; orig_i column exists in dispositioned
S["cid"]=[f"{r.prog}_{r.cell}_{int(r.orig_i)}" if "orig_i" in S and pd.notna(r.orig_i) else f"{r.prog}_{r.cell}" for r in S.itertuples()]
S["m158_cat"]=S.get("m_f158",np.nan)
keep=["group","cid","prog","cell","x","y","ra","dec","tier","m158_cat","disposition"]
base=S[keep].copy()
print(base.groupby("group").size().to_string(),flush=True)
# master-derived STAR_M / GAL_M (1084), frozen algorithm + Amendment 1 exclusion
targets=S[S.group=="TARGET"]
tset={(str(r.cell),float(r.x),float(r.y)) for r in targets.itertuples()}
def near_target(cell,x,y):
    for (c,tx,ty) in tset:
        if c==cell and (x-tx)**2+(y-ty)**2<=36**2: return True
    return False
cols=["prog","cell","x","y","ra","dec","ndet_f158","ext_f158","ext_f106","psf_f158"]
parts=[]
for fi,f in enumerate(sorted(glob.glob(f"{BASE}/work/highz/master/1084_*.parquet"))):
    df=pd.read_parquet(f,columns=cols); df["file_idx"]=fi; parts.append(df)
M=pd.concat(parts,ignore_index=True)
M["prog"]=M.prog.astype(str)
M["m158"]=31.4-2.5*np.log10(M.psf_f158.where(M.psf_f158>0))
cand=M[np.isfinite(M.m158)&(M.m158>=19.8)&(M.m158<=20.4)&(M.ndet_f158>=2)&(M.x>100)&(M.x<4900)&(M.y>100)&(M.y<4900)].copy()
print("mag/ndet candidates",len(cand),flush=True)
def isolated(r):
    # same-cell other master rows >22px (Amendment: >36px from targets checked separately by caller)
    sub=M[(M.cell==r.cell)]
    d2=(sub.x-r.x)**2+(sub.y-r.y)**2
    d2=d2[d2>0.01]
    return bool(len(d2)==0 or np.sqrt(d2.min())>22)
def pick(mask,label):
    C=cand[mask].copy()
    C["pri"]=(C.m158-20.03).abs()
    C=C.sort_values(["pri","ra","dec"]).reset_index(drop=True)
    out=[]
    for r in C.itertuples():
        if near_target(str(r.cell),float(r.x),float(r.y)): continue
        if not isolated(r): continue
        out.append({"group":label,"cid":f"1084_{r.cell}_{label}_{len(out)}","prog":"1084","cell":r.cell,
                    "x":r.x,"y":r.y,"ra":r.ra,"dec":r.dec,"tier":label,"m158_cat":r.m158,
                    "disposition":f"master {label} ext_f158={r.ext_f158} ext_f106={r.ext_f106}"})
        if len(out)>=5: break
    print(label,"picked",len(out),flush=True)
    return out
rows=pick((cand.ext_f158==0)&(cand.ext_f106==0),"STAR_M")+pick(cand.ext_f158>=0.5,"GAL_M")
allS=pd.concat([base,pd.DataFrame(rows)],ignore_index=True)
allS.to_csv(f"{BASE}/work/muse_qsohosts/results/sample.csv",index=False)
print(allS.groupby("group").size().to_string())
print(allS[["group","cid","prog","cell","ra","dec","m158_cat"]].to_string())
