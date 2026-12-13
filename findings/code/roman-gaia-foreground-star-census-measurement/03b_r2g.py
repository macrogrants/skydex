import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import numpy as np, pandas as pd
from scipy.spatial import cKDTree
OUT="work/muse_fgstars/results"; EPOCH=2026.8; RADIUS=1.0/3600.0
def propagate(G):
    ref=np.where(np.isfinite(G.ref_epoch.values),G.ref_epoch.values,2016.0); dt=EPOCH-ref
    rap=G.ra.values+(np.where(np.isfinite(G.pmra.values),G.pmra.values,0.0)*dt/3.6e6)/np.cos(np.radians(G.dec.values))
    decp=G.dec.values+np.where(np.isfinite(G.pmdec.values),G.pmdec.values,0.0)*dt/3.6e6
    return rap,decp
SHIFTS=[("E+60",60/3600.0,0.0),("W-60",-60/3600.0,0.0),("N+60",0.0,60/3600.0),("S-60",0.0,-60/3600.0),("real",0.0,0.0)]
rows=[]
for prog in ("1049","1062","1084"):
    S=pd.read_parquet(f"work/muse_gaiaorphans/sample_{prog}.parquet")
    # colour column: first available other-filter mag in sample
    ccol=None
    for cand in ("mag_f062","mag_f106","mag_F062","mag_F106"):
        if cand in S.columns: ccol=cand; break
    S["colour"]=S[ccol]-S["mag_f158"] if ccol else np.nan
    print(prog,"sample",len(S),"colour col",ccol,"mag_f158 range",float(S.mag_f158.min()),float(S.mag_f158.max()),flush=True)
    G=pd.read_parquet(f"{OUT}/gaia_tiers_{prog}.parquet")
    G=G[np.isfinite(G.ra.values)&np.isfinite(G.dec.values)].copy()
    rap,decp=propagate(G)
    dec0=float(np.median(G.dec.values))
    gxy=np.column_stack([rap*np.cos(np.radians(dec0)),decp])
    rxy=np.column_stack([S.ra.values*np.cos(np.radians(dec0)),S.dec.values])
    for sname,sx,sy in SHIFTS:
        t=cKDTree(gxy+np.array([sx,sy])); d,i=t.query(rxy,k=1,workers=1); h=d<=RADIUS
        r=dict(prog=prog,shift=sname,n_RBRIGHT=int(len(S)),n_any=int(h.sum()),
               n_PLX3=int((h&G.PLX3.values[i]).sum()),n_PLX5=int((h&G.PLX5.values[i]).sum()),n_PLX5_CLEAN=int((h&G.PLX5_CLEAN.values[i]).sum()))
        print(r,flush=True); rows.append(r)
        if sname=="real":
            S2=S.copy(); S2["gaia_any"]=h; S2["gaia_PLX3"]=h&G.PLX3.values[i]; S2["gaia_PLX5"]=h&G.PLX5.values[i]; S2["gaia_PLX5_CLEAN"]=h&G.PLX5_CLEAN.values[i]
            S2["gaia_G"]=np.where(h,G.phot_g_mean_mag.values[i],np.nan); S2["gaia_sep_as"]=d*3600.0
            S2.to_parquet(f"{OUT}/rbright2_matched_{prog}.parquet",index=False)
            for dim,col,edges,labels in [("m158","mag_f158",[-np.inf,17,18,19,20],["<17","17-18","18-19","19-20"]),("colour","colour",[-np.inf,0,0.5,1.0,1.5,np.inf],["<0","0-0.5","0.5-1.0","1.0-1.5",">=1.5"])]:
                lab=pd.cut(S2[col],bins=edges,labels=labels,include_lowest=True)
                lab=np.array([x if pd.notna(x) else "missing" for x in lab]); S2["_lab"]=lab
                for L in labels+["missing"]:
                    m=S2["_lab"]==L
                    if m.sum()==0: continue
                    rows.append(dict(prog=prog,shift="real_bin:"+dim+":"+L,n_RBRIGHT=int(m.sum()),n_any=int(S2.gaia_any[m].sum()),n_PLX3=int(S2.gaia_PLX3[m].sum()),n_PLX5=int(S2.gaia_PLX5[m].sum()),n_PLX5_CLEAN=int(S2.gaia_PLX5_CLEAN[m].sum())))
pd.DataFrame(rows).to_csv(f"{OUT}/r2g2_match_summary.csv",index=False)
print("R2G2 DONE")
