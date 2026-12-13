import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[v]="1"
import glob, sys
import numpy as np, pandas as pd
# Calibration diagnostic ONLY (RULES v1): pooled error-vs-flux curves per
# program/filter from cached L4 sky-cell catalogues (read-only).
# No per-cell depth/map is computed here.
cols=["psf_flux","psf_flux_err","filt"]
rows=[]
for prog in ["1049","1062","1084"]:
    files=sorted(glob.glob(f"work/highz/cat/{prog}/*.parquet"))
    print(prog,"files",len(files),flush=True)
    # accumulate per filter: flux, err arrays (float32 to bound memory)
    acc={}
    for i,f in enumerate(files):
        d=pd.read_parquet(f,columns=cols)
        d["filt"]=d["filt"].astype(str).str.lower()
        for filt,g in d.groupby("filt"):
            fl=g["psf_flux"].to_numpy(dtype=np.float64); er=g["psf_flux_err"].to_numpy(dtype=np.float64)
            m=np.isfinite(fl)&np.isfinite(er)&(fl>0)&(er>0)
            if filt not in acc: acc[filt]=[[],[]]
            acc[filt][0].append(fl[m].astype(np.float32)); acc[filt][1].append(er[m].astype(np.float32))
        if i%200==0: print(prog,i,flush=True)
    for filt,(fls,ers) in sorted(acc.items()):
        fl=np.concatenate(fls).astype(np.float64); er=np.concatenate(ers).astype(np.float64)
        mag=31.4-2.5*np.log10(fl); snr=fl/er
        print(prog,filt,"rows",len(fl),"SNR5-10 frac",float(((snr>=5)&(snr<10)).mean()),flush=True)
        # binned medians 20..29 step 0.5
        for lo in np.arange(19.0,29.5,0.5):
            m=(mag>=lo)&(mag<lo+0.5)
            n=int(m.sum())
            if n>=50:
                rows.append(dict(prog=prog,filt=filt,mag_lo=round(float(lo),2),mag_hi=round(float(lo+0.5),2),n=n,
                    med_flux=float(np.median(fl[m])),med_err=float(np.median(er[m])),med_snr=float(np.median(snr[m]))))
        # pooled recipes
        m510=(snr>=5)&(snr<10)
        q25=np.quantile(fl,0.25); mq=fl<=q25
        def mag5(sig): return 31.4-2.5*np.log10(5*sig)
        print(" ",filt,"sigma510",float(np.median(er[m510])),"mag5_510",float(mag5(np.median(er[m510]))),
              "n510",int(m510.sum()),"sigma_faintQ",float(np.median(er[mq])),"mag5_faintQ",float(mag5(np.median(er[mq]))),flush=True)
        rows.append(dict(prog=prog,filt=filt,mag_lo=np.nan,mag_hi=np.nan,n=int(m510.sum()),
            med_flux=float(np.median(fl[m510])) if m510.any() else np.nan,
            med_err=float(np.median(er[m510])) if m510.any() else np.nan, med_snr=float(np.median(snr[m510])) if m510.any() else np.nan))
    del acc
out=pd.DataFrame(rows)
# fit err^2 = s0^2 + (a*F)^2 per prog/filt on binned medians (n>=200, finite mag_lo)
fitrows=[]
for (prog,filt),g in out[out.mag_lo.notna()].groupby(["prog","filt"]):
    g=g[g.n>=200]
    if len(g)>=3:
        x=g.med_flux.values**2; y=g.med_err.values**2
        A=np.column_stack([np.ones_like(x),x]); coef, *_ = np.linalg.lstsq(A,y,rcond=None)
        s0=np.sqrt(max(coef[0],0)); a=np.sqrt(max(coef[1],0))
        fitrows.append(dict(prog=prog,filt=filt,s0_fit=float(s0),a_fit=float(a),nbins=len(g),
            mag5_from_s0=float(31.4-2.5*np.log10(5*s0)) if s0>0 else np.nan))
out.to_csv("work/muse_depthmaps/calib_bins.csv",index=False)
fd=pd.DataFrame(fitrows); fd.to_csv("work/muse_depthmaps/calib_fit.csv",index=False)
print(fd.to_string(),flush=True)
print("done",flush=True)
