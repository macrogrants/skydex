import os, sys
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
"""Scrambled-epoch calibration for the time-coherent sinusoid statistic.
Exposure permutation (same seed and permutations as 03_scrambled.py)
destroys phase coherence, unlike visit-mean chi2 whose scrambled value
stays high for large-amplitude variables because permutation preserves
each star marginal flux distribution. Recomputes sin_dchi (04b sinfit
path) real vs scrambled for matched varindex rows.
Usage: 03b_sinscr.py"""
import glob, importlib, json, numpy as np, pandas as pd
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),"..",".."))
WORK=os.path.join(ROOT,"work","muse_bulgecross")
BULGE=os.path.join(ROOT,"code","bulge")
sys.path.insert(0,BULGE)
S04=importlib.import_module("04_search")
V04=importlib.import_module("04b_varindex")
SEED=20261212

def main():
    allsin=pd.concat([pd.read_csv(f,usecols=["sin_dchi"]) for f in sorted(glob.glob(os.path.join(ROOT,"work","bulge","varindex","f?_n2_wfi??.csv")))],ignore_index=True)
    thr99=float(np.nanpercentile(allsin.sin_dchi,99)); thr999=float(np.nanpercentile(allsin.sin_dchi,99.9))
    frames=[]
    for fn in ("flagged_VSX.csv","flagged_VIVACE.csv","flagged_OGLE_OCVS.csv"):
        d=pd.read_csv(os.path.join(WORK,fn),low_memory=False)
        d=d[d.match_varindex==True].copy()
        frames.append(d[["catalogue","cat_id","cls","unit","star","roman_sin_dchi","roman_sig"]])
    M=pd.concat(frames,ignore_index=True)
    print("matched rows",len(M),"sin thr99",thr99,"thr999",thr999,flush=True)
    units=sorted(M.unit.unique()); uidx={u:i for i,u in enumerate(units)}
    rows=[]
    for unit in units:
        sub=M[M.unit==unit]; stars=sub.star.values.astype(int)
        z=np.load(os.path.join(ROOT,"work","bulge","lc",unit+".npz"))
        P=S04.prepare(z)
        f=P["f"][stars].astype(np.float64).copy(); g=P["g"]
        with np.errstate(all="ignore"):
            R=np.log(z["psf_flux"][stars][:,g].astype(np.float64)/z["aper04_flux"][stars][:,g])
            R=R-np.nanmedian(R,1)[:,None]
        f[(R>0.15)&(f<-0.03)]=np.nan
        t=P["t"]; e=sub.roman_sig.values.astype(np.float64)[:,None]*P["sj"][None,:]
        _,_,dreal,_=V04.sinfit(t,f,e)
        fsc=np.empty_like(f)
        for i,st in enumerate(stars):
            rng=np.random.default_rng([SEED,uidx[unit],int(st)])
            fsc[i]=f[i,rng.permutation(f.shape[1])]
        _,_,dscr,_=V04.sinfit(t,fsc,e)
        part=sub.copy(); part["sin_recomputed"]=dreal; part["sin_scrambled"]=dscr
        rows.append(part); print(unit,"done",len(part),flush=True)
    R=pd.concat(rows,ignore_index=True)
    R.to_csv(os.path.join(WORK,"sin_scrambled_matched.csv"),index=False)
    lines=[]
    def P(s): print(s,flush=True); lines.append(str(s))
    ratio=R.sin_recomputed.values/np.where(R.roman_sin_dchi.values>0,R.roman_sin_dchi.values,np.nan)
    P("sin recomputed/varindex ratio pct [50,90,99]: "+str([round(float(np.nanpercentile(ratio,x)),4) for x in (50,90,99)]))
    P("sin thr99=%.2f thr999=%.2f (all varindex stars)"%(thr99,thr999))
    for cat,sub in R.groupby("catalogue"):
        P(cat+" n=%d real-flag99=%.4f scrambled-flag99=%.4f real-flag999=%.4f scrambled-flag999=%.4f"%(
            len(sub),float((sub.sin_recomputed>thr99).mean()),float((sub.sin_scrambled>thr99).mean()),
            float((sub.sin_recomputed>thr999).mean()),float((sub.sin_scrambled>thr999).mean())))
    open(os.path.join(WORK,"sin_scrambled_summary.txt"),"w").write("\n".join(lines)+"\n")
if __name__=="__main__":
    main()
