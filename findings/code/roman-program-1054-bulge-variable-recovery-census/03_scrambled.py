import os, sys
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
"""Scrambled-epoch calibration of M_within for matched known variables.
One exposure-order permutation per star (seed 20261212 frozen in RULES),
vchi2 recomputed from cleaned detrended fluxes (bulge lcproc path) using
varindex sigmas. Real recomputation is checked against varindex vchi2.
Usage: 03_scrambled.py"""
import glob, importlib, json, numpy as np, pandas as pd
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),"..",".."))
WORK=os.path.join(ROOT,"work","muse_bulgecross")
BULGE=os.path.join(ROOT,"code","bulge")
sys.path.insert(0,BULGE)
S04=importlib.import_module("04_search")
SEED=20261212

def vchi2_of(f,e,lab):
    w=np.where(np.isfinite(f)&np.isfinite(e),1.0/np.where(np.isfinite(e),e,1.0)**2,0.0)
    fz=np.where(np.isfinite(f),f,0.0)
    sw=w.sum(1); mu=np.where(sw>0,(w*fz).sum(1)/np.where(sw>0,sw,1.0),0.0)
    out=np.zeros(len(f))
    for k in range(int(lab.max())+1):
        c=(lab==k); wk=w[:,c].sum(1)
        mk=np.where(wk>0,(w[:,c]*fz[:,c]).sum(1)/np.where(wk>0,wk,1.0),mu)
        out=np.where(wk>0,out+(mk-mu)**2*np.where(wk>0,wk,0.0),out)
    return out

def main():
    base=json.load(open(os.path.join(WORK,"baselines.json")))
    thr99=base["thr99"]
    frames=[]
    for fn in ("flagged_VSX.csv","flagged_VIVACE.csv","flagged_OGLE_OCVS.csv"):
        d=pd.read_csv(os.path.join(WORK,fn),low_memory=False)
        d=d[d.match_varindex==True].copy()
        d["srcfile"]=fn
        frames.append(d[["catalogue","cat_id","cls","unit","star","roman_vchi2","roman_sig"]])
    M=pd.concat(frames,ignore_index=True)
    print("matched varindex rows (all catalogues, with overlaps):",len(M),flush=True)
    units=sorted(M.unit.unique())
    uidx={u:i for i,u in enumerate(units)}
    rows=[]
    for ui,unit in enumerate(units):
        sub=M[M.unit==unit]
        stars=sub.star.values.astype(int)
        path=os.path.join(ROOT,"work","bulge","lc",unit+".npz")
        z=np.load(path)
        P=S04.prepare(z)
        # replicate 04b clean_f masking for the matched rows only (f already detrended, good exposures)
        f=P["f"][stars].astype(np.float64).copy()
        g=P["g"]
        with np.errstate(all="ignore"):
            R=np.log(z["psf_flux"][stars][:,g].astype(np.float64)/z["aper04_flux"][stars][:,g])
            R=R-np.nanmedian(R,1)[:,None]
        bad=(R>0.15)&(f<-0.03)
        f[bad]=np.nan
        lab=P["lab"]; sj=P["sj"]
        sig=sub.roman_sig.values.astype(np.float64)
        e=sig[:,None]*sj[None,:]
        vreal=vchi2_of(f,e,lab)
        vscr=np.empty(len(f))
        for i,st in enumerate(stars):
            rng=np.random.default_rng([SEED,uidx[unit],int(st)])
            perm=rng.permutation(f.shape[1])
            vscr[i]=vchi2_of(f[i:i+1,perm],e[i:i+1],lab)[0]
        part=sub.copy()
        part["vchi2_recomputed"]=vreal; part["vchi2_scrambled"]=vscr
        rows.append(part)
        print(unit,"done n=",len(part),flush=True)
    R=pd.concat(rows,ignore_index=True)
    R.to_csv(os.path.join(WORK,"scrambled_matched.csv"),index=False)
    lines=[]
    def P(s): print(s,flush=True); lines.append(str(s))
    ratio=R.vchi2_recomputed.values/np.where(R.roman_vchi2.values>0,R.roman_vchi2.values,np.nan)
    P("recomputed/ varindex vchi2 ratio percentiles [50,90,99]: "+str([round(float(np.nanpercentile(ratio,x)),4) for x in (50,90,99)]))
    P("frac within 20pct of varindex value: %.4f"%float(np.nanmean(np.abs(ratio-1)<0.2)))
    for cat,sub in R.groupby("catalogue"):
        P(cat+" n=%d real-flag(T99, recomputed)=%.4f scrambled-flag=%.4f varindex-flag=%.4f"%(
            len(sub),float((sub.vchi2_recomputed>thr99).mean()),float((sub.vchi2_scrambled>thr99).mean()),float((sub.roman_vchi2>thr99).mean())))
    open(os.path.join(WORK,"scrambled_summary.txt"),"w").write("\n".join(lines)+"\n")

if __name__=="__main__":
    main()
