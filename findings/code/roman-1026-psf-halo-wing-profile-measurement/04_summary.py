import os
os.environ.setdefault("OMP_NUM_THREADS","1"); os.environ.setdefault("OPENBLAS_NUM_THREADS","1")
os.environ.setdefault("MKL_NUM_THREADS","1"); os.environ.setdefault("NUMEXPR_NUM_THREADS","1")
# Summary stacks per frozen RULES. Inputs: profiles_long.csv, stars_measured.csv.
import json
import numpy as np, pandas as pd
OUT="work/muse_1026halo"; PIX_AS=0.11; PIX_AREA=PIX_AS**2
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
def main():
    P=pd.read_csv(f"{OUT}/profiles_long.csv"); S=pd.read_csv(f"{OUT}/stars_measured.csv")
    print("profile rows",len(P),"stars rows",len(S))
    print(S.groupby(["kind","kept"]).size() if "kept" in S else S.groupby("kind").size())
    # faint scaling factors
    bright_flux={tuple(k):float(np.median(g.psf_flux.values)) for k,g in P[P.kind=="bright"].groupby(["prog","filt","det"])}
    pooled_flux={tuple(k):float(np.median(g.psf_flux.values)) for k,g in P[P.kind=="bright"].groupby(["prog","filt"])}
    P["scale"]=1.0
    m=P.kind=="faint"
    for idx,r in P[m].iterrows():
        ref=bright_flux.get((r.prog,r.filt,int(r.det)), pooled_flux.get((r.prog,r.filt),np.nan))
        P.loc[idx,"scale"]=ref/r.psf_flux if r.psf_flux>0 else np.nan
    P["mean_scaled"]=P.mean_njy_pix*P.scale
    # stacks: replace mean_njy_pix by scaled for faint stack computation separately
    res={}
    res["det"]=stack(P[P.kind=="bright"], ["prog","filt","det"])
    res["pooled"]=stack(P[P.kind=="bright"], ["prog","filt"])
    res["pooled_median"]=stack(P[P.kind=="bright"].assign(mean_njy_pix=lambda d:d.median_njy_pix), ["prog","filt"])
    res["offset"]=stack(P[P.kind=="offset"], ["prog","filt"])
    Pf=P[P.kind=="faint"].copy(); Pf["mean_njy_pix"]=Pf["mean_scaled"]
    res["faint_scaled"]=stack(Pf, ["prog","filt"])
    res["faint_scaled_det"]=stack(Pf, ["prog","filt","det"])
    for k,df in res.items(): df.to_csv(f"{OUT}/stack_{k}.csv",index=False)
    # fractional profile pooled bright: divide SB nJy/arcsec2 by median star flux per progfilt
    pf=res["pooled"].copy()
    rows=[]
    for _,r in pf.iterrows():
        ref=pooled_flux.get((r.prog,r.filt),np.nan)
        sb=r.mean_njy_pix_med/PIX_AREA
        rows.append(dict(prog=r.prog,filt=r.filt,bin=int(r.bin),r_cen_as=r.r_cen_as,mu=float(mu_of(r.mean_njy_pix_med)),sb_njy_arcsec2=float(sb),frac_per_arcsec2=float(sb/ref) if ref else np.nan,median_star_mag=float(31.4-2.5*np.log10(ref)) if ref>0 else np.nan,n_stars=int(r.n_stars)))
    frac=pd.DataFrame(rows); frac.to_csv(f"{OUT}/profile_pooled.csv",index=False)
    # detector scatter at selected bins (bin indices): 4.4-6.6,13.2-17.6,33-44,82.5-110 as -> bins 6,9,12,15
    detsel=res["det"].copy(); detsel["mu"]=mu_of(detsel.mean_njy_pix_med.values)
    drows=[]
    for (prog,filt,bin_),sub in detsel[detsel.bin.isin([6,9,12,15])].groupby(["prog","filt","bin"]):
        v=sub.mu.values.astype(float); v=v[np.isfinite(v)]
        drows.append(dict(prog=prog,filt=filt,bin=int(bin_),r_lo_as=float(EDGES[int(bin_)]*PIX_AS),r_hi_as=float(EDGES[int(bin_)+1]*PIX_AS),n_det_with_nstars_ge2=int((sub.n_stars>=2).sum()),n_det=len(sub),mu_min=float(np.min(v)) if len(v) else np.nan,mu_med=float(np.median(v)) if len(v) else np.nan,mu_max=float(np.max(v)) if len(v) else np.nan))
    pd.DataFrame(drows).to_csv(f"{OUT}/detector_scatter.csv",index=False)
    # CROSS-SECTIONAL star-split (RULES 2026-12-14): odd/even EXPOSURE split is
    # NOT FEASIBLE for 1026 (exactly one exposure). Parity is by kept-star order
    # within the pooled (prog,filt) group (order of first appearance in profiles);
    # this is a star split, NOT an epoch split, and is labelled as such everywhere.
    Pb=P[P.kind=="bright"].copy()
    par={}
    for (prog,filt),g in Pb.groupby(["prog","filt"],sort=False):
        for i,sid in enumerate(dict.fromkeys(g.star_id.tolist())): par[(prog,filt,sid)]=i%2
    Pb["parity"]=[par.get((r.prog,r.filt,r.star_id),0) for r in Pb.itertuples()]
    srows=[]
    for (prog,filt,bin_),sub in Pb.groupby(["prog","filt","bin"]):
        a=sub[sub.parity==0]; b=sub[sub.parity==1]
        if len(a.star_id.unique())>=3 and len(b.star_id.unique())>=3:
            srows.append(dict(prog=prog,filt=filt,bin=int(bin_),n_even=int(a.star_id.nunique()),n_odd=int(b.star_id.nunique()),mean_even=float(np.median(a.mean_njy_pix)),mean_odd=float(np.median(b.mean_njy_pix)),absdiff_njy_pix=float(abs(np.median(a.mean_njy_pix)-np.median(b.mean_njy_pix)))))
    split=pd.DataFrame(srows); split.to_csv(f"{OUT}/split_half.csv",index=False)
    # quadrant anisotropy: per star-bin quad/radial for bins 4..15, aligned vs rotated pooled RMS deviation
    B=P[P.kind=="bright"].copy()
    qa=[]
    for prefix in ("quad","quadrot"):
        devs=[]; 
        for r in B.itertuples():
            if r.bin<4 or not (r.mean_njy_pix>0): continue
            qs=np.array([getattr(r,f"{prefix}{i}") for i in range(4)],float)
            if np.isfinite(qs).all() and qs.mean()>0:
                devs.append(np.sqrt(np.mean(((qs/qs.mean())-1)**2)))
        qa.append(float(np.median(devs)) if devs else np.nan)
    # wing-limit radii per progfilt pooled: mu crosses 26,27,28 outward
    wl={}
    for (prog,filt),g in frac.groupby(["prog","filt"]):
        g=g.sort_values("r_cen_as"); out={}
        for thr in (26.0,27.0,28.0):
            rr=np.nan
            mus=g.mu.values; rs=g.r_cen_as.values
            for i in range(1,len(g)):
                if np.isfinite(mus[i]) and np.isfinite(mus[i-1]) and mus[i-1]<thr<=mus[i]:
                    # interp mu vs log10 r
                    f=(thr-mus[i-1])/(mus[i]-mus[i-1]); rr=float(10**(np.log10(rs[i-1])+f*(np.log10(rs[i])-np.log10(rs[i-1])))); break
            if not np.isfinite(rr) and len(g) and np.isfinite(mus[0]) and mus[0]>=thr: rr=float(rs[0])
            out[f"r_mu{int(thr)}"]=rr
        wl[f"{prog}_{filt}"]=out
    # saturation counts
    sat={}
    for (kind),g in S.groupby("kind"):
        sat[kind]=dict(n_tested=int(len(g)),n_saturated=int(g.saturated.sum()) if "saturated" in g else 0,n_kept=int(g.kept.sum()) if "kept" in g else 0)
    summ=dict(n_profile_rows=int(len(P)),n_star_rows=int(len(S)),sat_counts=sat,quadrant_rms_aligned=qa[0],quadrant_rms_rotated=qa[1],wing_limit_radii_as=wl,
              n_bright_stars=int(P[P.kind=="bright"].star_id.nunique()),n_faint_stars=int(P[P.kind=="faint"].star_id.nunique()),n_offset_stars=int(P[P.kind=="offset"].star_id.nunique()),
              n_exposures=int(P.exp.nunique()),profile_pooled={f"{r.prog}_{r.filt}_b{int(r.bin)}":dict(r_cen_as=float(r.r_cen_as),mu=float(r.mu),frac=float(r.frac_per_arcsec2)) for r in frac.itertuples()})
    json.dump(summ,open(f"{OUT}/summary.json","w"),indent=1)
    # text summary
    lines=[f"profile rows {len(P)} star rows {len(S)} exposures {P.exp.nunique()}",
           f"bright stars {summ['n_bright_stars']} faint {summ['n_faint_stars']} offset {summ['n_offset_stars']}",
           f"quadrant RMS aligned {qa[0]:.4f} rotated {qa[1]:.4f}",
           "saturation: "+json.dumps(sat)]
    for k,v in wl.items(): lines.append(f"wing radii {k}: "+json.dumps({kk:(round(vv,2) if vv==vv else None) for kk,vv in v.items()}))
    if len(split): lines.append(f"star-split (cross-sectional, not epoch) median absdiff (nJy/pix) outer bins>=12: {float(split[split.bin>=12].absdiff_njy_pix.median()):.4f}" if (split.bin>=12).any() else "star-split outer: none")
    open(f"{OUT}/summary.txt","w").write("\n".join(lines)+"\n")
    print("\n".join(lines))
if __name__=="__main__": main()
