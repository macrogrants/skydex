import os
os.environ.setdefault("OMP_NUM_THREADS","1"); os.environ.setdefault("OPENBLAS_NUM_THREADS","1")
os.environ.setdefault("MKL_NUM_THREADS","1"); os.environ.setdefault("NUMEXPR_NUM_THREADS","1")
# Frozen selection (RULES.md, ecliptic adaptation of muse_psfhalo PR1061 method
# via muse_bulgehalo) from own L4 slim files. No pixels yet.
# ISOLATION (mandatory, crowded ecliptic fields): primary bright stars must satisfy ALL:
#   nn_distance > ISO_NN_AS arcsec
#   neighbour flux within R_ISO_AS arcsec (catalogue psf_flux sum, excl. self)
#       < ISO_FLUXRATIO * target psf_flux
#   at most ISO_N20_30 mag<20 neighbours within 30 arcsec
# Constants below are frozen in RULES.md before any L2 profile is measured.
ISO_NN_AS = 6.0
ISO_R_AS = 60.0
ISO_FLUXRATIO = 2.0
ISO_N20_30 = 1
import csv
import numpy as np, pandas as pd
from scipy.spatial import cKDTree
OUT="work/muse_ecliptichalo"
PIX_AS=0.11
def isolation_stats(t, idx):
    X=t.x_psf.values.astype(float); Y=t.y_psf.values.astype(float)
    flux=t.psf_flux.values.astype(float)
    mag=31.4-2.5*np.log10(np.where(flux>0,flux,np.nan))
    fin=np.isfinite(X)&np.isfinite(Y)&np.isfinite(flux)&(flux>0)
    pts=np.c_[X[fin],Y[fin]]; fl=flux[fin]; mg=mag[fin]
    orig=np.where(fin)[0]; pos={int(o):i for i,o in enumerate(orig)}
    tree=cKDTree(pts)
    r_iso=ISO_R_AS/PIX_AS; r30=30.0/PIX_AS
    out={}
    for bi in idx:
        if int(bi) not in pos: continue
        pi=pos[int(bi)]; cx,cy=float(X[bi]),float(Y[bi])
        ball=[j for j in tree.query_ball_point([cx,cy],r=r_iso) if j!=pi]
        fratio=float(np.nansum(fl[ball])/flux[bi]) if ball else 0.0
        fratio60=fratio
        near30=[j for j in tree.query_ball_point([cx,cy],r=r30) if j!=pi]
        n20=int(np.sum(mg[near30]<20.0)) if near30 else 0
        nn=float(t.nn_distance.values.astype(float)[bi])
        out[int(bi)]=dict(iso_nn_as=nn,iso_fluxratio=fratio,iso_fluxratio60=fratio60,iso_n20_30=n20,
                          iso_ok=bool(nn>ISO_NN_AS and fratio<ISO_FLUXRATIO and n20<=ISO_N20_30))
    return out
def main():
    exps=pd.read_csv(f"{OUT}/exposures_candidate.csv",dtype={"prog":str,"exp":str,"texp_class":str,"filt":str})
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
            # sufficient in these crowded ecliptic fields; see RULES.md). Faint
            # controls keep the PR1061 nn>3 rule (controls, not the sample).
            tc=str(e.texp_class); prog=str(e.prog)
            mb=base&(mag>=16.0)&(mag<18.5)&(t.nn_distance.values.astype(float)>ISO_NN_AS)
            subb=t[mb].sort_values(["x_psf","y_psf"])
            stats=isolation_stats(t, subb.cat_idx.values.astype(int))
            subb=subb[[stats.get(int(i),{}).get("iso_ok",False) for i in subb.cat_idx.values]].head(5)
            for rank,(_,r) in enumerate(subb.iterrows()):
                st=stats[int(r.cat_idx)]
                bright.append(dict(star_id=f"{prog}_{tc}_{e.exp}_wfi{det:02d}_b{rank}",prog=prog,texp_class=tc,filt=e.filt,exp=e.exp,det=det,test_rank=rank,cat_idx=int(r.cat_idx),x=float(r.x_psf),y=float(r.y_psf),mag=float(r.mag),psf_flux=float(r.psf_flux),nn=float(r.nn_distance),iso_nn_as=st["iso_nn_as"],iso_fluxratio=st["iso_fluxratio"],iso_fluxratio60=st["iso_fluxratio60"],iso_n20_30=st["iso_n20_30"]))
            # Faint controls are measured only in detector-exposures that have
            # at least one isolation-passing bright candidate (Amendment
            # 2026-12-14 in RULES.md, pre-measurement): a faint candidate
            # exists in nearly every ecliptic det-exp, and the scaled-faint
            # control is needed exactly where a bright profile is measured.
            if len(subb)==0: continue
            mf=base&(mag>=20.5)&(mag<22.0)&(t.nn_distance.values.astype(float)>3.0)
            subf=t[mf].sort_values(["x_psf","y_psf"]).head(1)
            for rank,(_,r) in enumerate(subf.iterrows()):
                faint.append(dict(star_id=f"{prog}_{tc}_{e.exp}_wfi{det:02d}_f{rank}",prog=prog,texp_class=tc,filt=e.filt,exp=e.exp,det=det,test_rank=rank,cat_idx=int(r.cat_idx),x=float(r.x_psf),y=float(r.y_psf),mag=float(r.mag),psf_flux=float(r.psf_flux),nn=float(r.nn_distance),iso_nn_as=np.nan,iso_fluxratio=np.nan,iso_n20_30=np.nan))
    pd.DataFrame(bright).to_csv(f"{OUT}/targets_bright_candidates.csv",index=False)
    pd.DataFrame(faint).to_csv(f"{OUT}/targets_faint.csv",index=False)
    print("bright candidates (isolated, test list, <=5/expdet):",len(bright))
    print("faint:",len(faint))
    b=pd.DataFrame(bright)
    if len(b): print(b.groupby(["prog","texp_class","filt"]).size())
    if len(faint): print(pd.DataFrame(faint).groupby(["prog","texp_class","filt"]).size())
if __name__=="__main__": main()
