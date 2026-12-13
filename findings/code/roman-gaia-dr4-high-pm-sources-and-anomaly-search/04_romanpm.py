import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import numpy as np, pandas as pd

def wlinfit(t,x,sx):
    """weighted slope per axis; t years, x arcsec, sx arcsec. Returns slope mas/yr, err mas/yr, nused."""
    ok=np.isfinite(x)&np.isfinite(t)
    t,x,sx=t[ok],x[ok],sx[ok]
    if len(t)<2 or np.ptp(t)<=0: return np.nan,np.nan,len(t)
    w=1.0/np.maximum(sx,1e-4)**2
    tw=np.sum(w*t)/np.sum(w); xw=np.sum(w*x)/np.sum(w)
    den=np.sum(w*(t-tw)**2)
    if den<=0: return np.nan,np.nan,len(t)
    slope=np.sum(w*(t-tw)*(x-xw))/den
    err=np.sqrt(1.0/den)
    return slope*1000.0, err*1000.0, len(t)  # arcsec/yr -> mas/yr

def yr(mjd): return 2016.0+(np.asarray(mjd,float)-57388.5)/365.25  # J2016.0 = MJD 57388.5 (A3 fix)

out_all=[]
for prog in ("1049","1062","1084"):
    R=pd.read_parquet(f"work/muse_gaia4pm/match_{prog}.parquet")
    pmx=np.full(len(R),np.nan); pmy=np.full(len(R),np.nan); ex=np.full(len(R),np.nan); ey=np.full(len(R),np.nan)
    nep_used=np.zeros(len(R),int); span_days=np.nan
    epochs_used=""
    if prog in ("1049","1062"):
        pdir="cosmos" if prog=="1049" else "edfs1062"
        M=pd.read_parquet(f"work/pm/{pdir}/roman_master.parquet")
        E=pd.read_csv(f"work/pm/{pdir}/exposures.csv")
        ep_mjd=E.groupby("epoch").mjd.median()
        epcols=[("xi_ep0","eta_ep0","n_ep0",0),("xi_ep1","eta_ep1","n_ep1",1)]
        if prog=="1049": epcols.append(("xi_ep2","eta_ep2","n_ep2",2))
        epcols=[c for c in epcols if c[0] in M.columns]
        idx={r:i for i,r in enumerate(M.rid.values)}
        ii=np.array([idx.get(r,-1) for r in R.rid.values])
        span_days=float(ep_mjd.max()-ep_mjd.min())
        epochs_used=";".join([f"ep{e}:MJD{ep_mjd[e]:.2f}" for _,_,_,e in epcols]+[f"span{span_days:.1f}d"])
        for j in range(len(R)):
            k=ii[j]
            if k<0: continue
            ts=[]; xs=[]; ys=[]; sxs=[]; sys_=[]
            for xc,yc,nc,e in epcols:
                n=M[nc].values[k] if nc in M else np.nan
                if not np.isfinite(n) or n<=0: continue
                s=float(np.maximum(M.xstd.values[k]/np.sqrt(n),0.005))
                s2=float(np.maximum(M.ystd.values[k]/np.sqrt(n),0.005))
                ts.append(yr(ep_mjd[e])); xs.append(M[xc].values[k]); ys.append(M[yc].values[k]); sxs.append(s); sys_.append(s2)
            if len(ts)>=2:
                pmx[j],ex[j],n1=wlinfit(np.array(ts),np.array(xs),np.array(sxs))
                pmy[j],ey[j],n2=wlinfit(np.array(ts),np.array(ys),np.array(sys_))
                nep_used[j]=n1
    else:
        P=pd.read_parquet("work/muse_gaiaorphans/pervisit_1084.parquet")
        E=pd.read_csv("data/index/exposures_1084.csv",usecols=["exp","mjd_mid"])
        E["visit"]=E.exp.str[6:].str.split("_").str[0]
        vmjd=E.groupby("visit").mjd_mid.median()
        P["mjd"]=P.visit.astype(str).map(lambda v: vmjd.get(v,np.nan))
        nmap=int(P.mjd.notna().sum()); ntot=len(P)
        span_days=float(P.mjd.max()-P.mjd.min())
        epochs_used=f"pervisit mapped {nmap}/{ntot} rows to MJD via exposures_1084 prefix; span {span_days:.1f}d; visits {P.visit.nunique()}"
        labidx={l:i for i,l in enumerate(R.lab.values)} if "lab" in R else {}
        dec0=np.radians(np.median(R.dec.values))
        for l,g in P.groupby("lab"):
            j=labidx.get(l)
            if j is None: continue
            g=g[np.isfinite(g.mjd.values)]
            if g.visit.nunique()<2: continue
            t=yr(g.mjd.values)
            x=(g.ra.values-np.median(g.ra.values))*np.cos(np.radians(g.dec.values))*3600.0
            y=(g.dec.values-np.median(g.dec.values))*3600.0
            sxv=max(np.std(x),0.01); syv=max(np.std(y),0.01)  # A4: per-visit sigma, no /sqrt(n) double-division
            pmx[j],ex[j],n1=wlinfit(t,x,np.full(len(g),sxv))
            pmy[j],ey[j],n2=wlinfit(t,y,np.full(len(g),syv))
            nep_used[j]=int(g.visit.nunique())
    with np.errstate(divide="ignore",invalid="ignore"):
        rom_snr=np.sqrt((pmx/ex)**2+(pmy/ey)**2)
        dx=pmx-R.g_pmra.values; dy=pmy-R.g_pmdec.values
        sxc=np.sqrt(ex**2+R.g_pmra_err.values**2); syc=np.sqrt(ey**2+R.g_pmdec_err.values**2)
        diff_snr2d=np.sqrt((dx/sxc)**2+(dy/syc)**2)
        diff=np.hypot(dx,dy)
    # A5 empirical recalibration: population = primary & Roman PM measured
    pop=R.primary.values&np.isfinite(pmx)&np.isfinite(dx)
    medx=np.nanmedian(dx[pop]); medy=np.nanmedian(dy[pop])
    sigx_emp=1.4826*np.nanmedian(np.abs(dx[pop]-medx)); sigy_emp=1.4826*np.nanmedian(np.abs(dy[pop]-medy))
    with np.errstate(divide="ignore",invalid="ignore"):
        diff_snr_emp=np.sqrt(((dx-medx)/sigx_emp)**2+((dy-medy)/sigy_emp)**2)
    diff_emp=np.hypot(dx-medx,dy-medy)
    print(prog,f"A5 empirical pop n={int(pop.sum())} meddiff=({medx:.1f},{medy:.1f}) MADsig=({sigx_emp:.1f},{sigy_emp:.1f})",flush=True)
    short_anom=(R.primary.values&(R.pm_snr.values>=5)&(rom_snr>=3)&(diff_snr2d>5)&(diff_snr_emp>5)&(diff_emp>20))
    agree3=(R.primary.values&(R.pm_snr.values>=5)&(rom_snr>=3)&(diff_snr2d<=3))
    O=pd.DataFrame({"rid":R.rid.values,"prog":prog,"pmx_roman":pmx,"pmy_roman":pmy,
        "pmx_roman_err":ex,"pmy_roman_err":ey,"roman_pm_snr":rom_snr,"nep_used":nep_used,
        "diff_pmx":dx,"diff_pmy":dy,"diff_snr2d":diff_snr2d,"diff_masyr":diff,
        "diff_snr_emp":diff_snr_emp,"diff_emp_masyr":diff_emp,
        "short_anomaly":short_anom,"short_agree3":agree3})
    O.to_parquet(f"work/muse_gaia4pm/romanpm_{prog}.parquet",index=False)
    out_all.append(O)
    # positive-control diagnostic: primary matched, Gaia PM SNR>=10, Roman SNR>=2: median diff stats (sign/units canary)
    sel=R.primary.values&(R.pm_snr.values>=10)&(rom_snr>=2)&np.isfinite(diff)
    print(prog,epochs_used,flush=True)
    print(prog,f"romanPM measured {int(np.isfinite(pmx).sum())}/{len(R)} canary n={int(sel.sum())}",
          ("meddiff=(%.1f,%.1f) mederr=(%.1f,%.1f) meddiffsnr=%.2f"%(np.nanmedian(dx[sel]),np.nanmedian(dy[sel]),np.nanmedian(ex[sel]),np.nanmedian(ey[sel]),np.nanmedian(diff_snr2d[sel]))) if sel.sum() else "canary empty",flush=True)
    print(prog,"SHORT anomalies:",int(short_anom.sum()),"agree3:",int(agree3.sum()),flush=True)
    if short_anom.any():
        print(O[short_anom].to_string(index=False),flush=True)
print("ROMANPM DONE")
