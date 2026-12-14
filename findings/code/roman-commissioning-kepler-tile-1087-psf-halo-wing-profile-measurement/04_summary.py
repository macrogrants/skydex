import os
os.environ.setdefault("OMP_NUM_THREADS","1"); os.environ.setdefault("OPENBLAS_NUM_THREADS","1")
os.environ.setdefault("MKL_NUM_THREADS","1"); os.environ.setdefault("NUMEXPR_NUM_THREADS","1")
# Summary stacks per frozen RULES (2026-12-14). Inputs: profiles_long.csv, stars_measured.csv.
# Includes (pre-frozen) bright-minus-offset excess and inner-annulus quadrant RMS.
import json
import numpy as np, pandas as pd
OUT="work/muse_kephalo"; PIX_AS=0.11; PIX_AREA=PIX_AS**2
EDGES=np.array([0,5,10,15,20,30,40,60,80,120,160,220,300,400,550,750,1000],float)
def mu_of(v):
    v=np.asarray(v,float)/PIX_AREA
    return np.where(v>0,31.4-2.5*np.log10(np.where(v>0,v,np.nan)),np.nan)
def rcen(b):
    return float(np.sqrt(EDGES[b]*EDGES[b+1])*PIX_AS) if EDGES[b]>0 else float(EDGES[b+1]*PIX_AS/2)
def stack(df, group_cols):
    rows=[]
    if len(df)==0: return pd.DataFrame()
    for keys,sub in df.groupby(group_cols+["bin"]):
        if not isinstance(keys,tuple): keys=(keys,)
        rec={c:k for c,k in zip(group_cols+["bin"],keys)}; b=int(rec["bin"])
        med=float(np.median(sub.mean_njy_pix.values))
        rec.update(r_lo_as=float(EDGES[b]*PIX_AS),r_hi_as=float(EDGES[b+1]*PIX_AS),r_cen_as=rcen(b),
                   n_stars=int(sub.star_id.nunique()),mean_njy_pix_med=med,median_njy_pix_med=float(np.median(sub.median_njy_pix.values)),
                   mean_mad=float(1.4826*np.median(np.abs(sub.mean_njy_pix.values-med))) if len(sub)>1 else 0.0)
        rec["mu_mean"]=float(mu_of(rec["mean_njy_pix_med"]))
        rows.append(rec)
    return pd.DataFrame(rows)
def main():
    P=pd.read_csv(f"{OUT}/profiles_long.csv"); S=pd.read_csv(f"{OUT}/stars_measured.csv")
    print("profile rows",len(P),"stars rows",len(S))
    print(S.groupby(["kind","kept"]).size())
    # faint scaling: F_ref median bright psf_flux same (filt,det); pooled fallback
    bright_flux={tuple(k):float(np.median(g.psf_flux.values)) for k,g in P[P.kind=="bright"].groupby(["filt","det"])}
    pooled_flux={tuple(k):float(np.median(g.psf_flux.values)) for k,g in P[P.kind=="bright"].groupby(["filt"])}
    P["scale"]=1.0
    for idx,r in P[P.kind=="faint"].iterrows():
        ref=bright_flux.get((r.filt,int(r.det)), pooled_flux.get((r.filt,),np.nan))
        P.loc[idx,"scale"]=ref/r.psf_flux if r.psf_flux>0 else np.nan
    P["mean_scaled"]=P.mean_njy_pix*P.scale
    res={}
    B=P[P.kind=="bright"]; F=P[P.kind=="faint"].copy(); F["mean_njy_pix"]=F["mean_scaled"]
    res["det"]=stack(B,["filt","det"])
    res["pooled"]=stack(B,["filt"])
    res["pooled_median"]=stack(B.assign(mean_njy_pix=lambda d:d.median_njy_pix),["filt"])
    res["epoch_pooled"]=stack(B,["epoch","filt"])
    res["epoch_det"]=stack(B,["epoch","filt","det"])
    res["offset"]=stack(P[P.kind=="offset"],["filt"])
    res["offset_det"]=stack(P[P.kind=="offset"],["filt","det"])
    res["faint_scaled"]=stack(F,["filt"])
    res["faint_scaled_det"]=stack(F,["filt","det"])
    for k,df in res.items(): df.to_csv(f"{OUT}/stack_{k}.csv",index=False)
    # excess over offset: pooled and per-detector
    def excess(br,off,cols,name):
        m=br.merge(off,on=cols+["bin","r_lo_as","r_hi_as","r_cen_as"],suffixes=("_b","_o"),how="left")
        rows=[]
        for r in m.itertuples():
            exc=float(r.mean_njy_pix_med_b-r.mean_njy_pix_med_o) if np.isfinite(r.mean_njy_pix_med_o) else np.nan
            rec={c:getattr(r,c) for c in cols}
            rec.update(bin=int(r.bin),r_lo_as=float(r.r_lo_as),r_hi_as=float(r.r_hi_as),r_cen_as=float(r.r_cen_as),
                       bright_mean=float(r.mean_njy_pix_med_b),bright_median=float(r.median_njy_pix_med_b),
                       offset_mean=float(r.mean_njy_pix_med_o) if np.isfinite(r.mean_njy_pix_med_o) else np.nan,
                       excess_over_offset=exc,mu_bright=float(mu_of(r.mean_njy_pix_med_b)),
                       mu_excess=float(mu_of(exc)) if np.isfinite(exc) else np.nan,
                       n_bright=int(r.n_stars_b),n_offset=int(r.n_stars_o) if np.isfinite(r.n_stars_o) else 0)
            rows.append(rec)
        df=pd.DataFrame(rows); df.to_csv(f"{OUT}/{name}",index=False); return df
    ex=excess(res["pooled"],res["offset"],["filt"],"stack_excess_over_offset.csv")
    # paired per-star excess diagnostic (reporting amendment 2026-12-14; headline unchanged)
    O=P[P.kind=="offset"].copy(); O["star_id"]=O.star_id.str.replace("_off$","",regex=True)
    M=B.merge(O,on=["star_id","bin"],suffixes=("_b","_o"))
    prows=[]
    for binn,sub in M.groupby("bin"):
        d=(sub.mean_njy_pix_b-sub.mean_njy_pix_o).values.astype(float); d=d[np.isfinite(d)]
        prows.append(dict(bin=int(binn),r_cen_as=rcen(int(binn)),n_paired=int(len(d)),paired_median_njy_pix=float(np.median(d)) if len(d) else np.nan,paired_mean_njy_pix=float(np.mean(d)) if len(d) else np.nan))
    pd.DataFrame(prows).to_csv(f"{OUT}/paired_excess.csv",index=False)
    exd=excess(res["det"],res["offset_det"],["filt","det"],"stack_excess_det.csv")
    # fractional pooled profile (F146)
    rows=[]
    for _,r in res["pooled"].iterrows():
        ref=pooled_flux.get((r.filt,),np.nan); sb=r.mean_njy_pix_med/PIX_AREA
        exc=float(ex[(ex.filt==r.filt)&(ex.bin==int(r.bin))].excess_over_offset.iloc[0]) if len(ex) else np.nan
        rows.append(dict(filt=r.filt,bin=int(r.bin),r_cen_as=r.r_cen_as,mu=float(mu_of(r.mean_njy_pix_med)),sb_njy_arcsec2=float(sb),frac_per_arcsec2=float(sb/ref) if ref else np.nan,
                         excess_njy_pix=exc,mu_excess=float(mu_of(exc)),frac_excess_per_arcsec2=float((exc/PIX_AREA)/ref) if ref and np.isfinite(exc) else np.nan,
                         median_star_mag=float(31.4-2.5*np.log10(ref)) if ref>0 else np.nan,n_stars=int(r.n_stars)))
    frac=pd.DataFrame(rows); frac.to_csv(f"{OUT}/profile_pooled.csv",index=False)
    # per-detector fractional (using per-det median bright flux)
    rows=[]
    for _,r in res["det"].iterrows():
        ref=bright_flux.get((r.filt,int(r.det)),np.nan); sb=r.mean_njy_pix_med/PIX_AREA
        rows.append(dict(filt=r.filt,det=int(r.det),bin=int(r.bin),r_cen_as=r.r_cen_as,mu=float(mu_of(r.mean_njy_pix_med)),frac_per_arcsec2=float(sb/ref) if ref else np.nan,n_stars=int(r.n_stars)))
    pd.DataFrame(rows).to_csv(f"{OUT}/profile_det.csv",index=False)
    # detector scatter at bins 6,9,12,15
    dsel=res["det"].copy(); dsel["mu"]=mu_of(dsel.mean_njy_pix_med.values); drows=[]
    for (filt,bin_),sub in dsel[dsel.bin.isin([6,9,12,15])].groupby(["filt","bin"]):
        v=sub.mu.values.astype(float); v=v[np.isfinite(v)]
        drows.append(dict(filt=filt,bin=int(bin_),r_lo_as=float(EDGES[int(bin_)]*PIX_AS),r_hi_as=float(EDGES[int(bin_)+1]*PIX_AS),n_det_with_nstars_ge2=int((sub.n_stars>=2).sum()),n_det=len(sub),mu_min=float(np.min(v)) if len(v) else np.nan,mu_med=float(np.median(v)) if len(v) else np.nan,mu_max=float(np.max(v)) if len(v) else np.nan))
    pd.DataFrame(drows).to_csv(f"{OUT}/detector_scatter.csv",index=False)
    # odd/even exposure split (pooled F146)
    Pb=B.copy(); exps=sorted(Pb.exp.unique()); par={e:i%2 for i,e in enumerate(exps)}
    Pb["parity"]=Pb.exp.map(par); srows=[]
    for (filt,bin_),sub in Pb.groupby(["filt","bin"]):
        a=sub[sub.parity==0]; bb=sub[sub.parity==1]
        if len(a.star_id.unique())>=3 and len(bb.star_id.unique())>=3:
            srows.append(dict(filt=filt,bin=int(bin_),n_even=int(a.star_id.nunique()),n_odd=int(bb.star_id.nunique()),mean_even=float(np.median(a.mean_njy_pix)),mean_odd=float(np.median(bb.mean_njy_pix)),absdiff_njy_pix=float(abs(np.median(a.mean_njy_pix)-np.median(bb.mean_njy_pix)))))
    split=pd.DataFrame(srows); split.to_csv(f"{OUT}/split_half.csv",index=False)
    # epoch split table (pooled per epoch already in epoch_pooled); diff per bin
    erows=[]
    ep=res["epoch_pooled"]
    for bin_,sub in ep.groupby("bin"):
        a=sub[sub.epoch=="A"]; bb=sub[sub.epoch=="B"]
        if len(a) and len(bb):
            erows.append(dict(bin=int(bin_),r_cen_as=float(a.r_cen_as.iloc[0]),mean_A=float(a.mean_njy_pix_med.iloc[0]),mean_B=float(bb.mean_njy_pix_med.iloc[0]),absdiff_njy_pix=float(abs(a.mean_njy_pix_med.iloc[0]-bb.mean_njy_pix_med.iloc[0])),n_A=int(a.n_stars.iloc[0]),n_B=int(bb.n_stars.iloc[0])))
    pd.DataFrame(erows).to_csv(f"{OUT}/epoch_split.csv",index=False)
    # quadrant RMS inner bins 4-6 aligned vs rotated (frozen), all-bin diagnostic
    def qrms(df,bins):
        out={}
        for prefix in ("quad","quadrot"):
            devs=[]
            for r in df.itertuples():
                if int(r.bin) not in bins or not (r.mean_njy_pix>0): continue
                qs=np.array([getattr(r,f"{prefix}{i}") for i in range(4)],float)
                if np.isfinite(qs).all() and qs.mean()>0: devs.append(np.sqrt(np.mean(((qs/qs.mean())-1)**2)))
            out[prefix]=(float(np.median(devs)) if devs else None, len(devs))
        return out
    qi=qrms(B,(4,5,6)); qa_all=qrms(B,tuple(range(4,16)))
    # wing crossings inner-only (bins<=6) for bright and excess pooled
    wl={}
    for col,lab in (("mu_bright","bright"),("mu_excess","excess")):
        out={}
        sub=ex[ex.bin<=6].sort_values("r_cen_as")
        for thr in (26.0,27.0,28.0):
            rr=None; mus=sub[col].values.astype(float); rs=sub.r_cen_as.values.astype(float)
            if len(mus) and np.isfinite(mus[0]) and mus[0]>=thr: rr=float(rs[0])
            else:
                for i in range(1,len(sub)):
                    if np.isfinite(mus[i]) and np.isfinite(mus[i-1]) and mus[i-1]<thr<=mus[i]:
                        f=(thr-mus[i-1])/(mus[i]-mus[i-1]); rr=float(10**(np.log10(rs[i-1])+f*(np.log10(rs[i])-np.log10(rs[i-1])))); break
            out[f"{lab}_r_mu{int(thr)}"]=rr
        wl["F146"]=out
    sat={}
    for kind,g in S.groupby("kind"):
        sat[kind]=dict(n_tested=int(len(g)),n_saturated=int(g.saturated.sum()),n_kept=int(g.kept.sum()))
    counts_ep={}
    for (kind,epoch),g in S.groupby(["kind","epoch"]):
        counts_ep[f"{kind}_{epoch}"]=dict(n_tested=int(len(g)),n_saturated=int(g.saturated.sum()),n_kept=int(g.kept.sum()))
    summ=dict(n_profile_rows=int(len(P)),n_star_rows=int(len(S)),sat_counts=sat,counts_by_epoch_kind=counts_ep,
              quadrant_inner_aligned=qi["quad"][0],quadrant_inner_rotated=qi["quadrot"][0],quadrant_inner_n=qi["quad"][1],
              quadrant_all_aligned=qa_all["quad"][0],quadrant_all_rotated=qa_all["quadrot"][0],
              wing_radii_inner=wl,n_bright_stars=int(B.star_id.nunique()),n_faint_stars=int(P[P.kind=="faint"].star_id.nunique()),
              n_offset_stars=int(P[P.kind=="offset"].star_id.nunique()),n_exposures=int(P.exp.nunique()),
              n_images=int(S.groupby(["exp","det"]).ngroups),
              profile_pooled={f"F146_b{int(r.bin)}":dict(r_cen_as=float(r.r_cen_as),mu=float(r.mu),frac=float(r.frac_per_arcsec2),mu_excess=float(r.mu_excess),frac_excess=float(r.frac_excess_per_arcsec2)) for r in frac.itertuples()})
    json.dump(summ,open(f"{OUT}/summary.json","w"),indent=1)
    lines=[f"profile rows {len(P)} star rows {len(S)} exposures {P.exp.nunique()} images {summ['n_images']}",
           f"bright stars {summ['n_bright_stars']} faint {summ['n_faint_stars']} offset {summ['n_offset_stars']}",
           f"quadrant inner aligned {qi['quad'][0]} rotated {qi['quadrot'][0]} n={qi['quad'][1]}",
           "saturation: "+json.dumps(sat), "by epoch: "+json.dumps(counts_ep),
           "wing radii inner: "+json.dumps(wl)]
    for b in (6,9,12,15):
        r3=ex[ex.bin==b]
        if len(r3): lines.append(f"bin{b} rcen={float(r3.r_cen_as.iloc[0]):.2f} bright={float(r3.bright_mean.iloc[0]):.4f} offset={float(r3.offset_mean.iloc[0]):.4f} excess={float(r3.excess_over_offset.iloc[0]):.4f} nJy/pix mu_bright={float(r3.mu_bright.iloc[0]) if np.isfinite(r3.mu_bright.iloc[0]) else None} mu_excess={float(r3.mu_excess.iloc[0]) if np.isfinite(r3.mu_excess.iloc[0]) else None}")
    pr=pd.read_csv(f"{OUT}/paired_excess.csv")
    for b in (4,5,6,7,9,12,15):
        r3=pr[pr.bin==b]
        if len(r3): lines.append(f"paired excess bin{b}: median={float(r3.paired_median_njy_pix.iloc[0]):.4f} mean={float(r3.paired_mean_njy_pix.iloc[0]):.4f} n={int(r3.n_paired.iloc[0])}")
    if len(split) and (split.bin>=12).any(): lines.append(f"split-half median absdiff outer bins>=12: {float(split[split.bin>=12].absdiff_njy_pix.median()):.4f} nJy/pix")
    open(f"{OUT}/summary.txt","w").write("\n".join(lines)+"\n")
    print("\n".join(lines))
if __name__=="__main__": main()
