import os
os.environ.setdefault("OMP_NUM_THREADS","1"); os.environ.setdefault("OPENBLAS_NUM_THREADS","1")
os.environ.setdefault("MKL_NUM_THREADS","1"); os.environ.setdefault("NUMEXPR_NUM_THREADS","1")
# Frozen selection (RULES 2026-12-14) from own L4 slim files. No pixels yet.
import numpy as np, pandas as pd
OUT="work/muse_1043halo"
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
            base=(snr>20)&(~t.is_extended.fillna(False).values.astype(bool))&(t.nn_distance.values.astype(float)>3.0)&(t.x_psf.values>=1020)&(t.x_psf.values<=3068)&(t.y_psf.values>=1020)&(t.y_psf.values<=3068)
            for lab,mlo,mhi,take,lst in (("bright",16.0,18.5,5,bright),("faint",20.5,22.0,1,faint)):
                m=base&(mag>=mlo)&(mag<mhi)
                sub=t[m].sort_values(["x_psf","y_psf"]).head(take)
                for rank,(_,r) in enumerate(sub.iterrows()):
                    sid=f"E{int(e.epoch)}_{e.exp}_wfi{det:02d}_{lab[0]}{rank}"
                    lst.append(dict(star_id=sid,prog=str(e.prog),epoch=int(e.epoch),date=str(e.date),filt=e.filt,exp=e.exp,det=det,test_rank=rank,cat_idx=int(r.cat_idx),x=float(r.x_psf),y=float(r.y_psf),mag=float(r.mag),psf_flux=float(r.psf_flux),nn=float(r.nn_distance)))
    pd.DataFrame(bright).to_csv(f"{OUT}/targets_bright_candidates.csv",index=False)
    pd.DataFrame(faint).to_csv(f"{OUT}/targets_faint.csv",index=False)
    print("bright candidates (test list, <=5/expdet):",len(bright))
    print("faint:",len(faint))
    b=pd.DataFrame(bright)
    if len(b): print(b.groupby(["epoch","filt"]).size())
if __name__=="__main__": main()
