import os
for k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ.setdefault(k,"1")
import glob, numpy as np, pandas as pd
W="work/muse_streaks"; EX=pd.read_csv(f"{W}/exposures_1020_all.csv"); expinfo={r.exp:r for r in EX.itertuples()}
def medsig(a):
    a=a[np.isfinite(a)]
    if len(a)<5: return np.nan,np.nan
    m=np.median(a); s=1.4826*np.median(np.abs(a-m)); return float(m),float(s if s>0 else np.nan)
cand=pd.read_csv("work/movers/candidates/candidates_final.csv")
cand=cand[cand["stare"].str.startswith("1020_")].copy()
print("1020 known candidates",len(cand), cand["id"].tolist())
rows=[]
for _,c in cand.iterrows():
    sid=c["sid"]; stare=c["stare"]
    f=f"work/movers/search/{stare}_S5_survivor_dets.csv"
    # survivor_dets may be per stare for S5; also try glob
    if not os.path.exists(f):
        g=glob.glob(f"work/movers/search/{stare}_*_survivor_dets.csv"); f=g[0] if g else f
    if not os.path.exists(f): print("missing",sid,f); continue
    D=pd.read_csv(f); D=D[D["sid"]==sid] if "sid" in D else D
    if len(D)==0:
        # members are row indices into stare dets; fall back: match by position/time in dets parquet skipped, record
        rows.append(dict(id=c["id"],sid=sid,note="sid not in survivor_dets")); continue
    for _,d in D.iterrows():
        exp=str(d.get("exp","")); filt=str(d.get("filt",c["stare"][-3:])).upper()
        # exp may be like r01020... ; find slim file
        sf=f"work/movers/cat/1020/{exp}_{filt.lower()}.parquet"
        if not os.path.exists(sf):
            g=glob.glob(f"work/movers/cat/1020/{exp}_*.parquet"); sf=g[0] if g else sf
        rate=float(c["rate"]); expt=float(expinfo[exp].exptime) if exp in expinfo else np.nan
        trail_pred=rate*expt/3600.0 if np.isfinite(expt) else np.nan
        rec=dict(id=c["id"],sid=sid,exp=exp,filt=filt,ra_det=float(d.get("ra_psf",np.nan)),dec_det=float(d.get("dec_psf",np.nan)),rate_arcsec_h=rate,exptime_s=expt,trail_pred_arcsec=trail_pred,matched=False)
        if not os.path.exists(sf): rec["note"]="slim file missing "+sf; rows.append(rec); continue
        S=pd.read_parquet(sf)
        # nearest within 0.5 arcsec (approx cos dec)
        dra=(S["ra_psf"].values-float(d.get("ra_psf",np.nan)))*3600*np.cos(np.radians(float(d.get("dec_psf",0))))
        ddec=(S["dec_psf"].values-float(d.get("dec_psf",np.nan)))*3600
        dist=np.hypot(dra,ddec); j=int(np.argmin(dist))
        if dist[j]>0.5: rec["note"]=f"no row within 0.5as nearest {dist[j]:.2f}"; rows.append(rec); continue
        rec["matched"]=True; rec["dist_arcsec"]=float(dist[j])
        pf=S["psf_flux"].values.astype(float); pe=S["psf_flux_err"].values.astype(float); sn=np.where(pe>0,pf/np.where(pe>0,pe,1),np.nan)
        mag=np.where(pf>0,31.4-2.5*np.log10(np.where(pf>0,pf,np.nan)),np.nan)
        ratio=np.where(pf>0,S["aper08_flux"].values.astype(float)/np.where(pf>0,pf,np.nan),np.nan)
        det=S["det"].values.astype(int)
        locm=(~S["is_extended"].values.astype(bool))&(sn>=30)&(mag>=18)&(mag<=22)&(S["nn_distance"].values>2)&(det==det[j])
        if locm.sum()<30: locm=(~S["is_extended"].values.astype(bool))&(sn>=30)&(mag>=18)&(mag<=22)&(S["nn_distance"].values>2)
        stats={}
        for nm,arr in dict(ell=S["ellipticity"].values.astype(float),semaj=S["semimajor"].values.astype(float),fwhm=S["fwhm"].values.astype(float),ratio=ratio).items():
            stats[nm]=medsig(arr[locm])
        ell=float(S["ellipticity"].values[j]); semaj=float(S["semimajor"].values[j]); semin=float(S["semiminor"].values[j]); fwhm=float(S["fwhm"].values[j])
        ok = (sn[j]>=5) and (S["det_significance"].values[j]>=5) and (19<=mag[j]<=28) and (S["nn_distance"].values[j]>=1.5) and (30<=S["x_psf"].values[j]<=4058) and (30<=S["y_psf"].values[j]<=4058)
        ok = ok and (ell>=stats["ell"][0]+max(6*(stats["ell"][1] or 1.0),0.25)) and (semaj>=stats["semaj"][0]+6*(stats["semaj"][1] or 1.0)) and (semaj>=0.35) and (semin>0 and semaj/semin>=1.8) and (fwhm>=stats["fwhm"][0]+4*(stats["fwhm"][1] or 1.0)) and (ratio[j]>=max(1.5,stats["ratio"][0]+5*(stats["ratio"][1] or 1.0)))
        rec.update(dict(mag_psf=float(mag[j]),sn_psf=float(sn[j]),ellipticity=ell,semimajor=semaj,semiminor=semin,fwhm=fwhm,aper_ratio=float(ratio[j]),trail_cuts_pass=bool(ok)))
        rows.append(rec)
R=pd.DataFrame(rows); R.to_csv(f"{W}/positive_control.csv",index=False)
print(R.groupby("id")["trail_cuts_pass"].agg(["sum","count"]) if "trail_cuts_pass" in R else R.head())
print("overall matched",int(R.get("matched",pd.Series(dtype=bool)).sum()),"pass",int(R.get("trail_cuts_pass",pd.Series(dtype=bool)).fillna(False).sum()),"rows",len(R))
