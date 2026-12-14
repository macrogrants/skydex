import os
os.environ.setdefault("OMP_NUM_THREADS","1"); os.environ.setdefault("OPENBLAS_NUM_THREADS","1")
os.environ.setdefault("MKL_NUM_THREADS","1"); os.environ.setdefault("NUMEXPR_NUM_THREADS","1")
# Summary stacks per frozen RULES (muse_psfhalo stacking, adapted groups).
# Groups: (filt,visit,det), pooled (filt,visit), radial (filt,visit,stratum)
# and F146 visits-pooled (stratum). Inputs: profiles_long.csv, stars_measured.csv.
import json
import numpy as np, pandas as pd
OUT="work/muse_m13halo"; PIX_AS=0.11; PIX_AREA=PIX_AS**2
EDGES=np.array([0,5,10,15,20,30,40,60,80,120,160,220,300,400,550,750,1000],float)
def mu_of(njy_pix):
    v=np.asarray(njy_pix,float)/PIX_AREA
    return np.where(v>0, 31.4-2.5*np.log10(np.where(v>0,v,np.nan)), np.nan)
def stack(df, group_cols):
    rows=[]
    if len(df)==0: return pd.DataFrame()
    for keys,sub in df.groupby(group_cols+["bin"]):
        if not isinstance(keys,tuple): keys=(keys,)
        rec={c:k for c,k in zip(group_cols+["bin"],keys)}
        b=int(rec["bin"])
        rec.update(r_lo_as=float(EDGES[b]*PIX_AS),r_hi_as=float(EDGES[b+1]*PIX_AS),
                   r_cen_as=float(np.sqrt(EDGES[b]*EDGES[b+1])*PIX_AS) if EDGES[b]>0 else float(EDGES[b+1]*PIX_AS/2),
                   n_stars=int(sub.star_id.nunique()),
                   mean_njy_pix_med=float(np.median(sub.mean_njy_pix.values)),
                   median_njy_pix_med=float(np.median(sub.median_njy_pix.values)),
                   mean_mad=float(1.4826*np.median(np.abs(sub.mean_njy_pix.values-np.median(sub.mean_njy_pix.values)))) if len(sub)>1 else 0.0,
                   med_r_clust_arcmin=float(np.median(sub.r_clust_arcmin.values)) if "r_clust_arcmin" in sub else np.nan)
        rec["mu_mean"]=float(mu_of(rec["mean_njy_pix_med"]))
        rows.append(rec)
    return pd.DataFrame(rows)
def crossings(g, cols_prefix="excess"):
    wl={}
    for thr in (26.0,27.0,28.0):
        col=f"mu_{cols_prefix}"; rr=None
        sub=g[g.bin<=6].sort_values("r_cen_as"); mus=sub[col].values; rs=sub.r_cen_as.values if "r_cen_as" in sub else sub.r_cen_as.values
        if len(mus) and np.isfinite(mus[0]) and mus[0]>=thr: rr=float(rs[0])
        else:
            for i in range(1,len(sub)):
                if np.isfinite(mus[i]) and np.isfinite(mus[i-1]) and mus[i-1]<thr<=mus[i]:
                    f=(thr-mus[i-1])/(mus[i]-mus[i-1]); rr=float(10**(np.log10(rs[i-1])+f*(np.log10(rs[i])-np.log10(rs[i-1])))); break
        wl[f"r_mu{int(thr)}"]=rr
    return wl
def main():
    P=pd.read_csv(f"{OUT}/profiles_long.csv"); S=pd.read_csv(f"{OUT}/stars_measured.csv")
    print("profile rows",len(P),"stars rows",len(S))
    if "kept" in S: print(S.groupby(["kind","kept"]).size())
    bright_flux={tuple(k):float(np.median(g.psf_flux.values)) for k,g in P[P.kind=="bright"].groupby(["filt","visit","det"])}
    pooled_flux={tuple(k):float(np.median(g.psf_flux.values)) for k,g in P[P.kind=="bright"].groupby(["filt","visit"])}
    P["scale"]=1.0
    m=P.kind=="faint"
    refmap={}
    for idx,r in P[m].iterrows():
        ref=bright_flux.get((r.filt,r.visit,int(r.det)), pooled_flux.get((r.filt,r.visit),np.nan))
        P.loc[idx,"scale"]=ref/r.psf_flux if r.psf_flux>0 else np.nan
    P["mean_scaled"]=P.mean_njy_pix*P.scale
    # Tier B faint scaling: reference = median brightB flux of same group
    if (P.kind=="brightB").any():
        bflux={tuple(k):float(np.median(g.psf_flux.values)) for k,g in P[P.kind=="brightB"].groupby(["filt","visit","det"])}
        bpflux={tuple(k):float(np.median(g.psf_flux.values)) for k,g in P[P.kind=="brightB"].groupby(["filt","visit"])}
        for idx,r in P[P.kind=="faintB"].iterrows():
            ref=bflux.get((r.filt,r.visit,int(r.det)), bpflux.get((r.filt,r.visit),np.nan))
            P.loc[idx,"mean_scaled"]=P.loc[idx,"mean_njy_pix"]*(ref/r.psf_flux if r.psf_flux>0 else np.nan)
    res={}
    res["det"]=stack(P[P.kind=="bright"], ["filt","visit","det"])
    res["pooled"]=stack(P[P.kind=="bright"], ["filt","visit"])
    res["pooled_median"]=stack(P[P.kind=="bright"].assign(mean_njy_pix=lambda d:d.median_njy_pix), ["filt","visit"])
    res["offset"]=stack(P[P.kind=="offset"], ["filt","visit"])
    Pf=P[P.kind=="faint"].copy(); Pf["mean_njy_pix"]=Pf["mean_scaled"]
    res["faint_scaled"]=stack(Pf, ["filt","visit"])
    res["faint_scaled_det"]=stack(Pf, ["filt","visit","det"])
    # radial splits (mandatory): per filt/visit/stratum, and F146 visits pooled per stratum
    res["radial"]=stack(P[P.kind=="bright"], ["filt","visit","radial_stratum"])
    res["radial_offset"]=stack(P[P.kind=="offset"], ["filt","visit","radial_stratum"])
    P146=P[(P.filt=="F146")&(P.kind=="bright")]
    res["f146_radial_pooledvisits"]=stack(P146, ["radial_stratum"])
    O146=P[(P.filt=="F146")&(P.kind=="offset")]
    res["f146_radial_offset"]=stack(O146, ["radial_stratum"])
    # Tier B / Tier C (Amendment A1) - separate stacks, never pooled above
    res["brightB"]=stack(P[P.kind=="brightB"], ["filt","visit"])
    res["offsetB"]=stack(P[P.kind=="offsetB"], ["filt","visit"])
    PfB=P[P.kind=="faintB"].copy(); PfB["mean_njy_pix"]=PfB["mean_scaled"]
    res["faintB_scaled"]=stack(PfB, ["filt","visit"])
    res["brightC"]=stack(P[P.kind=="brightC"], ["filt","visit"])
    res["offsetC"]=stack(P[P.kind=="offsetC"], ["filt","visit"])
    for k,df in res.items(): df.to_csv(f"{OUT}/stack_{k}.csv",index=False)
    # fractional profile pooled per filt/visit
    pf=res["pooled"].copy(); rows=[]
    for _,r in pf.iterrows():
        ref=pooled_flux.get((r.filt,r.visit),np.nan); sb=r.mean_njy_pix_med/PIX_AREA
        rows.append(dict(filt=r.filt,visit=r.visit,bin=int(r.bin),r_cen_as=r.r_cen_as,mu=float(mu_of(r.mean_njy_pix_med)),
                         sb_njy_arcsec2=float(sb),frac_per_arcsec2=float(sb/ref) if ref else np.nan,
                         median_star_mag=float(31.4-2.5*np.log10(ref)) if ref>0 else np.nan,n_stars=int(r.n_stars)))
    frac=pd.DataFrame(rows); frac.to_csv(f"{OUT}/profile_pooled.csv",index=False)
    # fractional profile per F146 radial stratum (visits pooled)
    rows=[]
    for _,r in res["f146_radial_pooledvisits"].iterrows():
        sub=P146[P146.radial_stratum==r.radial_stratum]; ref=float(np.median(sub.psf_flux.values)) if len(sub) else np.nan
        sb=r.mean_njy_pix_med/PIX_AREA
        rows.append(dict(radial_stratum=r.radial_stratum,bin=int(r.bin),r_cen_as=r.r_cen_as,mu=float(mu_of(r.mean_njy_pix_med)),
                         sb_njy_arcsec2=float(sb),frac_per_arcsec2=float(sb/ref) if ref else np.nan,
                         median_star_mag=float(31.4-2.5*np.log10(ref)) if ref>0 else np.nan,n_stars=int(r.n_stars),
                         med_r_clust_arcmin=float(r.med_r_clust_arcmin)))
    pd.DataFrame(rows).to_csv(f"{OUT}/profile_f146_radial.csv",index=False)
    # detector scatter at selected bins 6,9,12,15
    detsel=res["det"].copy(); detsel["mu"]=mu_of(detsel.mean_njy_pix_med.values); drows=[]
    for (filt,visit,bin_),sub in detsel[detsel.bin.isin([6,9,12,15])].groupby(["filt","visit","bin"]):
        v=sub.mu.values.astype(float); v=v[np.isfinite(v)]
        drows.append(dict(filt=filt,visit=visit,bin=int(bin_),r_lo_as=float(EDGES[int(bin_)]*PIX_AS),r_hi_as=float(EDGES[int(bin_)+1]*PIX_AS),
                          n_det_with_nstars_ge2=int((sub.n_stars>=2).sum()),n_det=len(sub),
                          mu_min=float(np.min(v)) if len(v) else np.nan,mu_med=float(np.median(v)) if len(v) else np.nan,mu_max=float(np.max(v)) if len(v) else np.nan))
    pd.DataFrame(drows).to_csv(f"{OUT}/detector_scatter.csv",index=False)
    # odd/even exposure split within (filt,visit)
    Pb=P[P.kind=="bright"].copy(); par={}
    for (filt,visit),g in Pb.groupby(["filt","visit"]):
        for i,e in enumerate(sorted(g.exp.unique())): par[(filt,visit,e)]=i%2
    Pb["parity"]=[par.get((r.filt,r.visit,r.exp),0) for r in Pb.itertuples()]; srows=[]
    for (filt,visit,bin_),sub in Pb.groupby(["filt","visit","bin"]):
        a=sub[sub.parity==0]; b=sub[sub.parity==1]
        if len(a.star_id.unique())>=3 and len(b.star_id.unique())>=3:
            srows.append(dict(filt=filt,visit=visit,bin=int(bin_),n_even=int(a.star_id.nunique()),n_odd=int(b.star_id.nunique()),
                              mean_even=float(np.median(a.mean_njy_pix)),mean_odd=float(np.median(b.mean_njy_pix)),
                              absdiff_njy_pix=float(abs(np.median(a.mean_njy_pix)-np.median(b.mean_njy_pix)))))
    split=pd.DataFrame(srows); split.to_csv(f"{OUT}/split_half.csv",index=False)
    # quadrant RMS inner bins 4-6 aligned vs rotated (bright)
    B=P[P.kind=="bright"]; qa={}
    for prefix in ("quad","quadrot"):
        devs=[]
        for r in B.itertuples():
            if int(r.bin) not in (4,5,6) or not (r.mean_njy_pix>0): continue
            qs=np.array([getattr(r,f"{prefix}{i}") for i in range(4)],float)
            if np.isfinite(qs).all() and qs.mean()>0: devs.append(np.sqrt(np.mean(((qs/qs.mean())-1)**2)))
        qa[prefix]=float(np.median(devs)) if devs else None; qa[prefix+"_n"]=int(len(devs))
    # wing-limit radii from bright pooled mu (bins<=6), per filt/visit
    wl={}
    for (filt,visit),g in frac.groupby(["filt","visit"]):
        gg=g.rename(columns={"mu":"mu_excess"}); wl[f"{filt}_{visit}"]=crossings(gg,"excess")
    sat={}
    for kind,g in S.groupby("kind"):
        sat[kind]=dict(n_tested=int(len(g)),n_saturated=int(g.saturated.sum()) if "saturated" in g else 0,n_kept=int(g.kept.sum()) if "kept" in g else 0)
    summ=dict(n_profile_rows=int(len(P)),n_star_rows=int(len(S)),sat_counts=sat,
              quadrant_rms_inner_aligned=qa.get("quad"),quadrant_rms_inner_rotated=qa.get("quadrot"),quadrant_inner_n=qa.get("quad_n"),
              wing_limit_radii_brightmu=wl,
              n_bright_stars=int(P[P.kind=="bright"].star_id.nunique()),n_brightB_stars=int(P[P.kind=="brightB"].star_id.nunique()) if (P.kind=="brightB").any() else 0,
              n_brightC_stars=int(P[P.kind=="brightC"].star_id.nunique()) if (P.kind=="brightC").any() else 0,
              n_faint_stars=int(P[P.kind=="faint"].star_id.nunique()),
              n_offset_stars=int(P[P.kind=="offset"].star_id.nunique()),n_exposures=int(P.exp.nunique()),
              groups_kept={f"{k[0]}_{k[1]}":int(v) for k,v in P[P.kind=="bright"].groupby(["filt","visit"]).star_id.nunique().items()},
              radial_kept_f146={str(k):int(v) for k,v in P146.groupby("radial_stratum").star_id.nunique().items()},
              profile_pooled={f"{r.filt}_{r.visit}_b{int(r.bin)}":dict(r_cen_as=float(r.r_cen_as),mu=float(r.mu),frac=float(r.frac_per_arcsec2)) for r in frac.itertuples()})
    json.dump(summ,open(f"{OUT}/summary.json","w"),indent=1)
    lines=[f"profile rows {len(P)} star rows {len(S)} exposures {P.exp.nunique()}",
           f"bright stars {summ['n_bright_stars']} faint {summ['n_faint_stars']} offset {summ['n_offset_stars']}",
           f"quadrant inner RMS aligned {qa.get('quad')} rotated {qa.get('quadrot')} n={qa.get('quad_n')}",
           "saturation: "+json.dumps(sat),
           "kept by filt_visit: "+json.dumps(summ["groups_kept"]),
           "F146 kept by radial stratum: "+json.dumps(summ["radial_kept_f146"])]
    for k,v in wl.items(): lines.append(f"wing radii brightmu {k}: "+json.dumps(v))
    if len(split) and (split.bin>=12).any(): lines.append(f"split-half median absdiff outer bins>=12: {float(split[split.bin>=12].absdiff_njy_pix.median()):.4f}")
    open(f"{OUT}/summary.txt","w").write("\n".join(lines)+"\n"); print("\n".join(lines))
if __name__=="__main__": main()
