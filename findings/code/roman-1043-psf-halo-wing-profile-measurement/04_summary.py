import os
os.environ.setdefault("OMP_NUM_THREADS","1"); os.environ.setdefault("OPENBLAS_NUM_THREADS","1")
os.environ.setdefault("MKL_NUM_THREADS","1"); os.environ.setdefault("NUMEXPR_NUM_THREADS","1")
# Summary stacks per frozen RULES (1043: per epoch/filter headline). Inputs profiles_long, stars_measured.
import json
import numpy as np, pandas as pd
OUT="work/muse_1043halo"; PIX_AS=0.11; PIX_AREA=PIX_AS**2
EDGES=np.array([0,5,10,15,20,30,40,60,80,120,160,220,300,400,550,750,1000],float)
def mu_of(njy_pix):
    v=np.asarray(njy_pix,float)/PIX_AREA
    return np.where(v>0, 31.4-2.5*np.log10(np.where(v>0,v,np.nan)), np.nan)
def stack(df, group_cols):
    rows=[]
    for keys,sub in df.groupby(group_cols+["bin"]):
        if not isinstance(keys,tuple): keys=(keys,)
        rec={c:k for c,k in zip(group_cols+["bin"],keys)}
        b=int(rec["bin"])
        rec.update(r_lo_as=float(EDGES[b]*PIX_AS),r_hi_as=float(EDGES[b+1]*PIX_AS),r_cen_as=float(np.sqrt(EDGES[b]*EDGES[b+1])*PIX_AS) if EDGES[b]>0 else float(EDGES[b+1]*PIX_AS/2),
                   n_stars=int(sub.star_id.nunique()),mean_njy_pix_med=float(np.median(sub.mean_njy_pix.values)),median_njy_pix_med=float(np.median(sub.median_njy_pix.values)),
                   mean_mad=float(1.4826*np.median(np.abs(sub.mean_njy_pix.values-np.median(sub.mean_njy_pix.values)))) if len(sub)>1 else 0.0)
        rec["mu_mean"]=float(mu_of(rec["mean_njy_pix_med"]))
        rows.append(rec)
    return pd.DataFrame(rows)
def frac_table(pooled, group_cols, fluxmap):
    rows=[]
    for _,r in pooled.iterrows():
        key=tuple(r[c] for c in group_cols)
        ref=fluxmap.get(key,np.nan)
        sb=float(r.mean_njy_pix_med)/PIX_AREA
        d={c:r[c] for c in group_cols}
        d.update(bin=int(r.bin),r_cen_as=float(r.r_cen_as),r_lo_as=float(r.r_lo_as),r_hi_as=float(r.r_hi_as),mu=float(mu_of(r.mean_njy_pix_med)),sb_njy_arcsec2=sb,frac_per_arcsec2=float(sb/ref) if ref and ref>0 else np.nan,median_star_mag=float(31.4-2.5*np.log10(ref)) if ref and ref>0 else np.nan,n_stars=int(r.n_stars),mean_njy_pix_med=float(r.mean_njy_pix_med),median_njy_pix_med=float(r.median_njy_pix_med))
        rows.append(d)
    return pd.DataFrame(rows)
def main():
    P=pd.read_csv(f"{OUT}/profiles_long.csv"); S=pd.read_csv(f"{OUT}/stars_measured.csv")
    print("profile rows",len(P),"star rows",len(S))
    print(S.groupby(["kind","kept"]).size() if "kept" in S else S.groupby("kind").size())
    bright_flux={tuple(k):float(np.median(g.psf_flux.values)) for k,g in P[P.kind=="bright"].groupby(["epoch","filt","det"])}
    ef_flux={tuple(k):float(np.median(g.psf_flux.values)) for k,g in P[P.kind=="bright"].groupby(["epoch","filt"])}
    f_flux={tuple(k):float(np.median(g.psf_flux.values)) for k,g in P[P.kind=="bright"].groupby(["filt"])}
    P["scale"]=1.0
    m=P.kind=="faint"
    for idx,r in P[m].iterrows():
        ref=bright_flux.get((int(r.epoch),r.filt,int(r.det)), ef_flux.get((int(r.epoch),r.filt), f_flux.get((r.filt,),np.nan)))
        P.loc[idx,"scale"]=ref/r.psf_flux if r.psf_flux>0 else np.nan
    P["mean_scaled"]=P.mean_njy_pix*P.scale
    res={}
    res["det_epoch"]=stack(P[P.kind=="bright"], ["epoch","filt","det"])
    res["epoch_filt"]=stack(P[P.kind=="bright"], ["epoch","filt"])
    res["filt"]=stack(P[P.kind=="bright"], ["filt"])
    res["epoch_filt_median"]=stack(P[P.kind=="bright"].assign(mean_njy_pix=lambda d:d.median_njy_pix), ["epoch","filt"])
    res["filt_median"]=stack(P[P.kind=="bright"].assign(mean_njy_pix=lambda d:d.median_njy_pix), ["filt"])
    res["offset_epoch"]=stack(P[P.kind=="offset"], ["epoch","filt"])
    res["offset_filt"]=stack(P[P.kind=="offset"], ["filt"])
    Pf=P[P.kind=="faint"].copy(); Pf["mean_njy_pix"]=Pf["mean_scaled"]
    res["faint_scaled_epoch"]=stack(Pf, ["epoch","filt"])
    res["faint_scaled_filt"]=stack(Pf, ["filt"])
    for k,df in res.items(): df.to_csv(f"{OUT}/stack_{k}.csv",index=False)
    frac_ef=frac_table(res["epoch_filt"],["epoch","filt"],ef_flux); frac_ef.to_csv(f"{OUT}/profile_epoch_filt.csv",index=False)
    frac_f=frac_table(res["filt"],["filt"],f_flux); frac_f.to_csv(f"{OUT}/profile_filt.csv",index=False)
    # detector scatter per filt (pooled epochs) at key bins
    detp=stack(P[P.kind=="bright"], ["filt","det"])
    detp.to_csv(f"{OUT}/stack_det_filt.csv",index=False)
    drows=[]
    for (filt,bin_),sub in detp[detp.bin.isin([6,9,12,15])].groupby(["filt","bin"]):
        v=mu_of(sub.mean_njy_pix_med.values); v=v[np.isfinite(v)]
        drows.append(dict(filt=filt,bin=int(bin_),r_lo_as=float(EDGES[int(bin_)]*PIX_AS),r_hi_as=float(EDGES[int(bin_)+1]*PIX_AS),n_det_with_nstars_ge2=int((sub.n_stars>=2).sum()),n_det=len(sub),mu_min=float(np.min(v)) if len(v) else np.nan,mu_med=float(np.median(v)) if len(v) else np.nan,mu_max=float(np.max(v)) if len(v) else np.nan))
    pd.DataFrame(drows).to_csv(f"{OUT}/detector_scatter.csv",index=False)
    # epoch split absdiff per filt/bin: max pairwise absdiff among E0,E1,E2 medians, and E0 vs (E1+E2 pooled median approx via epoch_filt rows)
    srows=[]
    ef=res["epoch_filt"]
    for (filt,bin_),sub in ef.groupby(["filt","bin"]):
        vals=sub.dropna(subset=["mean_njy_pix_med"])
        if len(vals)>=2:
            srows.append(dict(filt=filt,bin=int(bin_),n_epochs=int(len(vals)),max_absdiff_njy_pix=float(vals.mean_njy_pix_med.max()-vals.mean_njy_pix_med.min()),mean_absdiff_njy_pix=float(np.mean(np.abs(vals.mean_njy_pix_med.values-np.median(vals.mean_njy_pix_med.values))))))
    split=pd.DataFrame(srows); split.to_csv(f"{OUT}/split_epoch.csv",index=False)
    # quadrant RMS inner bins 4-6 and all bins>=4
    B=P[P.kind=="bright"].copy()
    def qrms(bins):
        out={}
        for prefix in ("quad","quadrot"):
            devs=[]
            for r in B.itertuples():
                if int(r.bin) not in bins or not (r.mean_njy_pix>0): continue
                qs=np.array([getattr(r,f"{prefix}{i}") for i in range(4)],float)
                if np.isfinite(qs).all() and qs.mean()>0:
                    devs.append(np.sqrt(np.mean(((qs/qs.mean())-1)**2)))
            out[prefix]=float(np.median(devs)) if devs else np.nan
            out[prefix+"_n"]=int(len(devs))
        return out
    q_inner=qrms((4,5,6)); q_all=qrms(tuple(range(4,16)))
    # saturation counts per epoch/filt/kind
    sat={}
    for (epoch,filt,kind),g in S.groupby(["epoch","filt","kind"]):
        sat[f"E{int(epoch)}_{filt}_{kind}"]=dict(n_tested=int(len(g)),n_saturated=int(g.saturated.sum()) if "saturated" in g else 0,n_kept=int(g.kept.sum()) if "kept" in g else 0)
    sat_all={}
    for kind,g in S.groupby("kind"):
        sat_all[kind]=dict(n_tested=int(len(g)),n_saturated=int(g.saturated.sum()),n_kept=int(g.kept.sum()))
    summ=dict(n_profile_rows=int(len(P)),n_star_rows=int(len(S)),sat_counts=sat_all,sat_by_epoch_filt=sat,
              quadrant_rms_inner=q_inner,quadrant_rms_all=q_all,
              n_bright_stars=int(P[P.kind=="bright"].star_id.nunique()),n_faint_stars=int(P[P.kind=="faint"].star_id.nunique()),n_offset_stars=int(P[P.kind=="offset"].star_id.nunique()),
              n_exposures=int(P.exp.nunique()),
              groups=sorted([f"E{int(k[0])}_{k[1]}" for k in ef_flux.keys()]))
    json.dump(summ,open(f"{OUT}/summary.json","w"),indent=1)
    lines=[f"profile rows {len(P)} star rows {len(S)} exposures {P.exp.nunique()}",
           f"bright stars {summ['n_bright_stars']} faint {summ['n_faint_stars']} offset {summ['n_offset_stars']}",
           f"quadrant inner aligned {q_inner['quad']:.4f} rotated {q_inner['quadrot']:.4f} n={q_inner['quad_n']}",
           f"quadrant all aligned {q_all['quad']:.4f} rotated {q_all['quadrot']:.4f} n={q_all['quad_n']}",
           "saturation all: "+json.dumps(sat_all)]
    for k in sorted(sat): lines.append(f"sat {k}: "+json.dumps(sat[k]))
    if len(split):
        lines.append(f"epoch split median maxabsdiff inner bins4-6: {float(split[split.bin.isin([4,5,6])].max_absdiff_njy_pix.median()):.4f}")
        lines.append(f"epoch split median maxabsdiff outer bins>=12: {float(split[split.bin>=12].max_absdiff_njy_pix.median()):.4f}")
    open(f"{OUT}/summary.txt","w").write("\n".join(lines)+"\n")
    print("\n".join(lines))
if __name__=="__main__": main()
