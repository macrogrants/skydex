"""muse_1007flatpix 04_planted: per-pixel planted recovery (RULES.md).
Deterministic white per-pixel pattern P (RMS 5e-3, seed 20261215) added
to f of every frame of one group in a dedicated re-read pass, with
unplanted accumulators in the same pass. Target (F146,wfi07) if
measurable else first measurable sorted group. PASS iff corr>=0.9 and
RMS ratio in [0.5,2.0]."""
import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import sys
sys.path.insert(0,"code/muse_1007flatpix")
import numpy as np, pandas as pd
import pixlib
W="work/muse_1007flatpix"
def rms(v):
    v=np.asarray(v,dtype=np.float64); v=v[np.isfinite(v)]
    return float(np.sqrt(np.mean(v*v))) if v.size else np.nan
def main():
    man=pd.read_csv(f"{W}/sample.csv",dtype={"exp":str})
    summ=pd.read_csv(f"{W}/summary_partial.csv"); summ=summ[summ["status"]=="DONE"]
    meas=summ[(summ["valid_frac"]>=0.80)&(summ["n_ok_E"]>=3)&(summ["n_ok_L"]>=3)].sort_values("grp")
    target="F146_wfi07"
    if target not in set(meas["grp"]):
        target=sorted(meas["grp"])[0] if len(meas) else target
    filt,det=target.split("_",1)
    manf=man[man["filt"]==filt].sort_values("start").reset_index(drop=True)
    shape=None; P=None; acc={}
    for _,r in manf.iterrows():
        exp=str(r["exp"]); half=str(r["pointing_half"])
        res=pixlib.measure_frame_full(exp,det,filt=filt)
        if shape is None:
            shape=res["shape"]
            rng=np.random.default_rng(20261215)
            P=(rng.standard_normal(shape)*5e-3).astype(np.float32)
            for k in ("sE","sL","sEp","sLp"): acc[k]=np.zeros(shape,dtype=np.float32)
            for k in ("cE","cL"): acc[k]=np.zeros(shape,dtype=np.uint16)
        if pixlib.is_badq(res):
            continue
        u=res["usable"]; f=res["f"]
        fz=np.where(u,f,np.float32(0.0)).astype(np.float32)
        fzp=np.where(u,f+P,np.float32(0.0)).astype(np.float32)
        if half=="early":
            acc["sE"]+=fz; acc["sEp"]+=fzp; acc["cE"]+=u.astype(np.uint16)
        else:
            acc["sL"]+=fz; acc["sLp"]+=fzp; acc["cL"]+=u.astype(np.uint16)
        del res,fz,fzp
    vall=(acc["cE"]>=3)&(acc["cL"]>=3)
    def combined(sa,sb):
        out=np.full(shape,np.nan,dtype=np.float32)
        c=acc["cE"].astype(np.float32)+acc["cL"].astype(np.float32)
        out[vall]=((sa[vall]+sb[vall])/c[vall]).astype(np.float32)
        return out
    Hall,vHall=pixlib.highpass(combined(acc["sE"],acc["sL"]),vall)
    Hallp,_=pixlib.highpass(combined(acc["sEp"],acc["sLp"]),vall)
    lo,hi,medH,sigH=pixlib.clip_bounds(Hall,vHall,nsig=5.0)
    D=pixlib.apply_clip(Hallp,lo,hi)-pixlib.apply_clip(Hall,lo,hi)
    HP,vHP=pixlib.highpass(P,vall); HPc=pixlib.apply_clip(HP,lo,hi)
    m=vHall&vHP&np.isfinite(D)&np.isfinite(HPc)
    corr=pixlib.pearson(D[m],HPc[m])
    ratio=rms(D[m])/rms(HPc[m]) if rms(HPc[m])>0 else np.nan
    status="PASS" if (np.isfinite(corr) and corr>=0.9 and 0.5<=ratio<=2.0) else "FAIL"
    rows=[dict(case="planted",grp=target,corr_vs_P=corr,amplitude_ratio=ratio,status=status,
               rms_diff_1e3=rms(D[m])*1e3,rms_Php_1e3=rms(HPc[m])*1e3,n_pix=int(m.sum())),
          dict(case="null",grp=target,corr_vs_P=np.nan,amplitude_ratio=0.0,
               status="reported (P=0 identically zero by construction)",
               rms_diff_1e3=0.0,rms_Php_1e3=0.0,n_pix=int(m.sum()))]
    pd.DataFrame(rows).to_csv(f"{W}/planted.csv",index=False)
    lines=[f"planted group {target} P rms 5e-3 white per-pixel seed 20261215",
           f"corr {corr:.4f} ratio {ratio:.4f} status {status} n_pix {int(m.sum())}"]
    open(f"{W}/planted_report.txt","w").write("\n".join(lines)+"\n")
    print("\n".join(lines))
if __name__=="__main__":
    main()
