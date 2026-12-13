import os
os.environ["OMP_NUM_THREADS"]="1"; os.environ["OPENBLAS_NUM_THREADS"]="1"; os.environ["MKL_NUM_THREADS"]="1"; os.environ["NUMEXPR_NUM_THREADS"]="1"
import numpy as np, pandas as pd
from scipy.spatial import cKDTree
SEED=20261212; rng=np.random.default_rng(SEED)
ANNULI=[(30,90),(90,180),(180,360)]
cent=pd.read_csv("work/muse_clusterLF/results/clusters_final.csv")
def harmonics(phi):
    n=len(phi); out={}
    for m in (1,2):
        a=2*np.mean(np.cos(m*phi)) if n else np.nan; b=2*np.mean(np.sin(m*phi)) if n else np.nan
        A=float(np.hypot(a,b)); ph=float(np.degrees(np.arctan2(b,a)/m)%(360.0/m)) if n else np.nan
        sig=float(np.sqrt(2.0/n)) if n else np.nan
        out[m]=dict(a=float(a),b=float(b),A=A,phase_deg=ph,sigma=sig,S=float(A/sig) if n else np.nan)
    return out
def coverage(tree,r0,r1):
    if tree is None: return np.nan
    rr=r0+(np.arange(6)+0.5)*(r1-r0)/6.0; ph=np.arange(36)*2*np.pi/36
    tx=(rr[:,None]*np.cos(ph)[None,:]).ravel(); ty=(rr[:,None]*np.sin(ph)[None,:]).ravel()
    d,_=tree.query(np.c_[tx,ty]); return float(np.mean(d<45))
def measure(x,y,mask_bright_keep,ra0,dec0,label,cid,prog):
    # x,y: tangent offsets (arcsec) of ALL sample sources wrt this centre, precomputed by caller per centre
    r=np.hypot(x,y); phi=np.arctan2(y,x)
    near=r<800
    tree=cKDTree(np.c_[x[near],y[near]]) if near.sum()>10 else None
    rows=[]
    for (r0,r1) in ANNULI:
        sel=(r>=r0)&(r<r1)&mask_bright_keep
        ph=phi[sel]; n=int(sel.sum()); cov=coverage(tree,r0,r1)
        h=harmonics(ph)
        # bootstrap errors (400 resamples) for valid annuli with n>=30
        bsa={}; bsb={}
        if n>=30:
            c1=np.cos(ph); s1=np.sin(ph); c2=np.cos(2*ph); s2=np.sin(2*ph)
            A1=[];A2=[];B1=[];B2=[]
            for _ in range(400):
                idx=rng.integers(0,n,n)
                A1.append(2*c1[idx].mean()); B1.append(2*s1[idx].mean()); A2.append(2*c2[idx].mean()); B2.append(2*s2[idx].mean())
            bsa[1]=float(np.std(A1,ddof=1)); bsb[1]=float(np.std(B1,ddof=1)); bsa[2]=float(np.std(A2,ddof=1)); bsb[2]=float(np.std(B2,ddof=1))
        else:
            bsa={1:np.nan,2:np.nan}; bsb={1:np.nan,2:np.nan}
        # 8 sector counts (45 deg bins from +x axis)
        sec=np.bincount((((ph%(2*np.pi)))/(np.pi/4)).astype(int)%8,minlength=8) if n else np.zeros(8,int)
        for m in (1,2):
            rows.append(dict(kind=label,prog=prog,cid=cid,ra0=ra0,dec0=dec0,r0=r0,r1=r1,m=m,N=n,cov=cov,
                             a=h[m]["a"],b=h[m]["b"],A=h[m]["A"],phase_deg=h[m]["phase_deg"],sigma=h[m]["sigma"],S=h[m]["S"],
                             boot_sd_a=bsa.get(m,np.nan),boot_sd_b=bsb.get(m,np.nan),
                             sectors=";".join(str(int(v)) for v in sec)))
    return rows
real_rows=[]; scr_rows=[]; shift_rows=[]
for prog in [1049,1061,1062,1084]:
    df=pd.read_parquet(f"work/muse_clusters/cat/sample2_{prog}.parquet")
    ra=df.ra.values.astype(float); dec=df.dec.values.astype(float)
    mcol="m158" if "m158" in df else None
    print(f"PROG {prog} n={len(df)} mcol={mcol} cols={list(df.columns)}",flush=True)
    g=cent[cent.prog==prog]
    centres=[(str(c.cluster_id),float(c.ra_used),float(c.dec_used)) for _,c in g.iterrows()]
    if prog==1061:
        c0=g.iloc[0]; centres.append(("Abell3128_parent_ACT_secondary",float(c0.parent_ra),float(c0.parent_dec)))
    all_ra_dec=[(float(r.ra_used),float(r.dec_used)) for _,r in cent.iterrows()]
    for cid,ra0,dec0 in centres:
        cd=np.cos(np.radians(dec0)); x=(ra-ra0)*cd*3600.0; y=(dec-dec0)*3600.0; r=np.hypot(x,y)
        keep=np.ones(len(df),bool)
        if mcol:
            bright=df[mcol].values.astype(float)<17.5
            bx=(ra[bright]-ra0)*cd*3600.0; by=(dec[bright]-dec0)*3600.0
            # sources within 20 arcsec of any bright distinct source are masked; approximate with KDTree on bright offsets (global tangent wrt centre is fine locally <~1deg)
            btree=cKDTree(np.c_[bx,by])
            dnear,_=btree.query(np.c_[x,y])
            keep=~(dnear<20)
            # never mask the bright sources themselves out by distance to themselves? frozen: exclude within 20 of a distinct bright source; bright source distance 0 to itself -> excluded; identical for controls, stated.
        rows=measure(x,y,keep,ra0,dec0,"real",cid,prog); real_rows+=rows
        print(" real",cid,[(rr["r0"],rr["m"],round(rr["A"],3),round(rr["S"],2)) for rr in rows],flush=True)
        if cid.startswith("Abell3128_parent"): continue
        # phi-scramble controls: keep r and mask, random phi (20 trials)
        phi=np.arctan2(y,x); rr_all=r
        for t in range(20):
            ph_s=rng.uniform(-np.pi,np.pi,len(phi))
            xs=rr_all*np.cos(ph_s); ys=rr_all*np.sin(ph_s)
            srows=measure(xs,ys,keep,ra0,dec0,f"scramble{t}","",cid,prog) if False else None
            # cheaper: direct harmonics in annuli without bootstrap/coverage
            for (r0,r1) in ANNULI:
                sel=(rr_all>=r0)&(rr_all<r1)&keep; h=harmonics(ph_s[sel])
                for m in (1,2): scr_rows.append(dict(prog=prog,cid=cid,trial=t,r0=r0,r1=r1,m=m,N=int(sel.sum()),A=h[m]["A"],S=h[m]["S"]))
        # shifted centres: 8 at 800 arcsec, identical pipeline (no bootstrap: boot_sd nan via n<30 trick avoided by direct calc below)
        for k in range(8):
            th=np.radians(45*k); dra=800*np.cos(th)/cd/3600.0; ddec=800*np.sin(th)/3600.0
            sra0=ra0+dra; sdec0=dec0+ddec
            # distance to nearest verified centre (used list, all progs approx same-prog check + global)
            dnn=min(np.hypot((sra0-a)*np.cos(np.radians(sdec0))*3600,(sdec0-b)*3600) for a,b in all_ra_dec)
            sx=(ra-sra0)*cd*3600.0; sy=(dec-sdec0)*3600.0; sr=np.hypot(sx,sy); sphi=np.arctan2(sy,sx)
            snear=sr<800; stree=cKDTree(np.c_[sx[snear],sy[snear]]) if snear.sum()>10 else None
            for (r0,r1) in ANNULI:
                sel=(sr>=r0)&(sr<r1)&keep; cov=coverage(stree,r0,r1); h=harmonics(sphi[sel])
                for m in (1,2): shift_rows.append(dict(prog=prog,cid=cid,k=k,ra0=sra0,dec0=sdec0,dnn_verified=dnn,r0=r0,r1=r1,m=m,N=int(sel.sum()),cov=cov,A=h[m]["A"],S=h[m]["S"],a=h[m]["a"],b=h[m]["b"]))
    del df
real=pd.DataFrame(real_rows); real.to_csv("work/muse_clusteraz/results/harmonics_real.csv",index=False)
pd.DataFrame(scr_rows).to_csv("work/muse_clusteraz/results/controls_scramble.csv",index=False)
pd.DataFrame(shift_rows).to_csv("work/muse_clusteraz/results/controls_shifted.csv",index=False)
print("done",len(real),len(scr_rows),len(shift_rows))
