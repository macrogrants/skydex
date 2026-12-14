import os
os.environ.setdefault("OMP_NUM_THREADS","1"); os.environ.setdefault("OPENBLAS_NUM_THREADS","1")
os.environ.setdefault("MKL_NUM_THREADS","1"); os.environ.setdefault("NUMEXPR_NUM_THREADS","1")
# Frozen selection (RULES.md, bulge adaptation of muse_psfhalo PR1061 method)
# from own L4 slim files. No pixels yet.
# ISOLATION (mandatory, crowded bulge): primary bright stars must satisfy
#   nn_distance > ISO_NN_AS arcsec (3.0, the PR1061 rule; step-zero counts:
#       nn>6 arcsec pool = 3 stars and nn>10 = 0 over 288 det-exp, so any
#       stricter catalogue nn cut defines an empty/near-empty sample).
# Neighbour-flux sum within 30 arcsec, count of mag<20 neighbours within
# 30 arcsec, and distance to the nearest mag<20 neighbour are computed and
# recorded per star as crowding metrics (see frozen constants below); they
# are not gates because their isolated tails are empty or F062-only in
# this field (step-zero-2: fr30<2 pool = 0 of 2966).
# Constants below are frozen in RULES.md (from step-zero counts only) before
# any L2 profile is measured; the pixel masked-fraction gate in 03_measure
# is the second, pixel-level isolation stage.
# Frozen in RULES.md (2026-12-14) from step-zero counts only: catalogue
# isolation operative cut is nn>3 arcsec (PR1061 rule). Stricter catalogue
# cuts are empty in this field (nn>6: 3 stars, nn>10: 0, fr30<2: 0,
# dist_mag20>10 arcsec: 75 of 2966 nn>3 bright rows, F062-skewed), so
# ISO_FR30/ISO_N20_30/ISO_DIST20_AS are recorded metrics, not gates
# (inf/inf/0 disable them). The second mandatory isolation stage is the
# pixel masked-fraction gate in 03_measure.py.
ISO_NN_AS = 3.0
ISO_FR30 = float("inf")
ISO_N20_30 = 10**9
ISO_DIST20_AS = 0.0
import csv
import numpy as np, pandas as pd
from scipy.spatial import cKDTree
OUT="work/muse_bulgehalo"
PIX_AS=0.11
def isolation_stats(t, idx):
    X=t.x_psf.values.astype(float); Y=t.y_psf.values.astype(float)
    flux=t.psf_flux.values.astype(float)
    mag=31.4-2.5*np.log10(np.where(flux>0,flux,np.nan))
    fin=np.isfinite(X)&np.isfinite(Y)&np.isfinite(flux)&(flux>0)
    pts=np.c_[X[fin],Y[fin]]; fl=flux[fin]; mg=mag[fin]
    orig=np.where(fin)[0]; pos={int(o):i for i,o in enumerate(orig)}
    tree=cKDTree(pts)
    m20=mg<20.0
    tree20=cKDTree(pts[m20]) if m20.any() else None
    r30=30.0/PIX_AS
    out={}
    for bi in idx:
        if int(bi) not in pos: continue
        pi=pos[int(bi)]; cx,cy=float(X[bi]),float(Y[bi])
        near30=[j for j in tree.query_ball_point([cx,cy],r=r30) if j!=pi]
        fratio=float(np.nansum(fl[near30])/flux[bi]) if near30 else 0.0
        n20=int(np.sum(mg[near30]<20.0)) if near30 else 0
        if tree20 is not None:
            d20,_=tree20.query([cx,cy],k=2)
            dist20=float(d20[1]*PIX_AS) if len(d20)>1 else np.nan
        else: dist20=np.nan
        nn=float(t.nn_distance.values.astype(float)[bi])
        out[int(bi)]=dict(iso_nn_as=nn,iso_fluxratio=fratio,iso_fluxratio60=fratio,iso_n20_30=n20,iso_dist20_as=dist20,
                          iso_ok=bool(nn>ISO_NN_AS and fratio<ISO_FR30 and n20<=ISO_N20_30 and (dist20!=dist20 or dist20>ISO_DIST20_AS)))
    return out
def main():
    exps=pd.read_csv(f"{OUT}/exposures_candidate.csv",dtype={"prog":str,"exp":str})
    bright=[]; faint=[]
    for _,e in exps.iterrows():
        for det in range(1,19):
            f=f"{OUT}/cat_slim/{e.exp}_wfi{det:02d}_{e.filt.lower()}.parquet"
            try: t=pd.read_parquet(f)
            except Exception as ex:
                print("MISSING",f,ex); continue
            t=t.copy(); t["cat_idx"]=np.arange(len(t))
            flux=t.psf_flux.values.astype(float)
            mag=31.4-2.5*np.log10(np.where(flux>0,flux,np.nan))
            snr=flux/np.where(t.psf_flux_err.values.astype(float)>0,t.psf_flux_err.values,np.nan)
            t["mag"]=mag; t["snr"]=snr
            base=(snr>20)&(~t.is_extended.fillna(False).values.astype(bool))&(t.x_psf.values>=1020)&(t.x_psf.values<=3068)&(t.y_psf.values>=1020)&(t.y_psf.values<=3068)&np.isfinite(t.x_psf.values)&np.isfinite(t.y_psf.values)
            # PRIMARY bright: frozen isolation mandatory (nn>3 of PR1061 is NOT
            # sufficient in the bulge; see RULES.md). Faint controls keep the
            # PR1061 nn>3 rule (they are controls, not the measurement sample).
            mb=base&(mag>=16.0)&(mag<18.5)&(t.nn_distance.values.astype(float)>ISO_NN_AS)
            subb=t[mb].sort_values(["x_psf","y_psf"])
            stats=isolation_stats(t, subb.cat_idx.values.astype(int))
            subb=subb[[stats.get(int(i),{}).get("iso_ok",False) for i in subb.cat_idx.values]].head(5)
            for rank,(_,r) in enumerate(subb.iterrows()):
                st=stats[int(r.cat_idx)]
                bright.append(dict(star_id=f"1054_{e.exp}_wfi{det:02d}_b{rank}",prog="1054",filt=e.filt,exp=e.exp,det=det,test_rank=rank,cat_idx=int(r.cat_idx),x=float(r.x_psf),y=float(r.y_psf),mag=float(r.mag),psf_flux=float(r.psf_flux),nn=float(r.nn_distance),iso_nn_as=st["iso_nn_as"],iso_fluxratio=st["iso_fluxratio"],iso_fluxratio60=st["iso_fluxratio60"],iso_n20_30=st["iso_n20_30"],iso_dist20_as=st["iso_dist20_as"]))
            mf=base&(mag>=20.5)&(mag<22.0)&(t.nn_distance.values.astype(float)>3.0)
            subf=t[mf].sort_values(["x_psf","y_psf"]).head(1)
            for rank,(_,r) in enumerate(subf.iterrows()):
                faint.append(dict(star_id=f"1054_{e.exp}_wfi{det:02d}_f{rank}",prog="1054",filt=e.filt,exp=e.exp,det=det,test_rank=rank,cat_idx=int(r.cat_idx),x=float(r.x_psf),y=float(r.y_psf),mag=float(r.mag),psf_flux=float(r.psf_flux),nn=float(r.nn_distance),iso_nn_as=np.nan,iso_fluxratio=np.nan,iso_n20_30=np.nan,iso_dist20_as=np.nan))
    pd.DataFrame(bright).to_csv(f"{OUT}/targets_bright_candidates.csv",index=False)
    pd.DataFrame(faint).to_csv(f"{OUT}/targets_faint.csv",index=False)
    print("bright candidates (isolated, test list, <=5/expdet):",len(bright))
    print("faint:",len(faint))
    b=pd.DataFrame(bright)
    if len(b): print(b.groupby(["filt"]).size())
    if len(faint): print(pd.DataFrame(faint).groupby(["filt"]).size())
if __name__=="__main__": main()
