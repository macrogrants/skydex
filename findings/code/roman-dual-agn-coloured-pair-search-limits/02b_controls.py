import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
import numpy as np, pandas as pd, json
from scipy.spatial import cKDTree
BASE="the project root"; OUT=f"{BASE}/work/muse_dualagn/results"
def unit(ra,dec):
    r=np.deg2rad(np.asarray(ra,float)); d=np.deg2rad(np.asarray(dec,float))
    return np.column_stack([np.cos(d)*np.cos(r),np.cos(d)*np.sin(r),np.sin(d)])
def chord(t): return 2*np.sin(np.deg2rad(t/3600.0)/2)
def count_pairs(ra,dec,rmin=1.0,rmax=10.0):
    if len(ra)<2: return 0
    U=unit(ra,dec); pr=cKDTree(U).query_pairs(chord(rmax),output_type="ndarray")
    if len(pr)==0: return 0
    dots=np.einsum("ij,ij->i",U[pr[:,0]],U[pr[:,1]]); th=np.rad2deg(np.arccos(np.clip(dots,-1,1)))*3600
    return int((th>=rmin).sum())
def dedup_n(ra,dec,mag):
    U=unit(ra,dec); pr=cKDTree(U).query_pairs(chord(0.5),output_type="ndarray")
    parent=list(range(len(ra)))
    def find(x):
        while parent[x]!=x: parent[x]=parent[parent[x]]; x=parent[x]
        return x
    for a,b in pr:
        x,y=find(int(a)),find(int(b))
        if x!=y: parent[max(x,y)]=min(x,y)
    groups={}
    for i in range(len(ra)): groups.setdefault(find(i),[]).append(i)
    keep=[mem[int(np.lexsort((ra[mem],mag[mem]))[0])] for mem in groups.values()]
    return np.array(sorted(keep))
BOX={"1062P":[(-0.40,1.05),(-0.35,0.50),(-0.35,0.45)],"1084A":[(-0.50,0.60),(-0.35,0.50),(-0.35,0.45)]}
rows=[]
for prog,tier in [("1062","1062P"),("1084","1084A")]:
    C=pd.read_parquet(f"{OUT}/clean_{prog}_{tier}.parquet"); C=C[C.magtier.isin(["A","B"])].reset_index(drop=True)
    B=pd.read_parquet(f"{OUT}/box_{prog}_{tier}.parquet"); B=B[B.magtier.isin(["A","B"])].reset_index(drop=True)
    # dense-cell diagnostic (raw box)
    vc=B.cell.value_counts(); print(prog,"top cells",vc.head(3).to_dict(),flush=True)
    # real deduped
    Bd=B.reset_index(drop=True); keep=dedup_n(Bd.ra.values,Bd.dec.values,Bd.m_f158.values)
    real=count_pairs(Bd.ra.values[keep],Bd.dec.values[keep]); Nded=len(keep)
    # C1a label permutation among clean positions, N per magtier = raw box N per magtier, dedup per realisation
    rng=np.random.default_rng(20261213); c1a=[]; nlab=[]
    strata={m:np.where(C.magtier.values==m)[0] for m in ["A","B"]}
    nbox={m:int((B.magtier.values==m).sum()) for m in ["A","B"]}
    for it in range(200):
        sel=[]
        for m in ["A","B"]:
            sel.append(rng.choice(strata[m],size=nbox[m],replace=False))
        sel=np.concatenate(sel); kp=dedup_n(C.ra.values[sel],C.dec.values[sel],C.m_f158.values[sel])
        nlab.append(len(kp)); c1a.append(count_pairs(C.ra.values[sel][kp],C.dec.values[sel][kp]))
    c1a=np.array(c1a)
    # C1b uniform in cells (centres = clean medians per cell ever in masters? clean cells only; noted)
    cells=C.groupby("cell").agg(ra_c=("ra","median"),dec_c=("dec","median")).reset_index()
    rngb=np.random.default_rng(20261216); c1b=[]
    for it in range(200):
        ci=rngb.integers(0,len(cells),size=Nded); ra_c=cells.ra_c.values[ci]; dec_c=cells.dec_c.values[ci]
        dec_s=dec_c+rngb.uniform(-0.03665,0.03665,size=Nded); ra_s=ra_c+rngb.uniform(-0.03665,0.03665,size=Nded)/np.cos(np.deg2rad(dec_c))
        c1b.append(count_pairs(ra_s,dec_s))
    c1b=np.array(c1b)
    # C3 recompute with N reported (20)
    box=BOX[tier]; rng3=np.random.default_rng(20261215); c3=[]; n3=[]
    cols=[C[f"c{j+1}"].values for j in range(3)]
    for it in range(20):
        ok=np.ones(len(C),bool)
        for j,(lo,hi) in enumerate(box):
            vv=np.empty(len(C))
            for m in ["A","B"]:
                ix=np.where(C.magtier.values==m)[0]; vv[ix]=cols[j][rng3.permutation(ix)]
            ok&=(vv>=lo)&(vv<=hi)
        n3.append(int(ok.sum())); c3.append(count_pairs(C.ra.values[ok],C.dec.values[ok]))
    c3=np.array(c3)
    r=dict(prog=prog,tier=tier,real_dedup_pairs=int(real),N_raw=int(len(B)),N_dedup=int(Nded),
           C1a_mean=float(c1a.mean()),C1a_sd=float(c1a.std(ddof=1)),C1a_min=int(c1a.min()),C1a_max=int(c1a.max()),
           C1b_mean=float(c1b.mean()),C1b_sd=float(c1b.std(ddof=1)),C1b_min=int(c1b.min()),C1b_max=int(c1b.max()),
           C3_mean=float(c3.mean()),C3_sd=float(c3.std(ddof=1)),C3_Nmean=float(np.mean(n3)),
           top_cell=str(vc.index[0]),top_cell_n=int(vc.iloc[0]),top2_cell=str(vc.index[1]),top2_cell_n=int(vc.iloc[1]))
    rows.append(r); print(r,flush=True)
    json.dump(dict(C1a_counts=c1a.tolist(),C1b_counts=c1b.tolist(),C3_counts=c3.tolist(),C3_N=n3),open(f"{OUT}/controls02b_{prog}.json","w"))
pd.DataFrame(rows).to_csv(f"{OUT}/controls02b_summary.csv",index=False); print("DONE02B")
