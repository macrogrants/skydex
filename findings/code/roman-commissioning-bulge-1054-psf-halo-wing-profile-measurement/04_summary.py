import os
os.environ.setdefault("OMP_NUM_THREADS","1"); os.environ.setdefault("OPENBLAS_NUM_THREADS","1")
os.environ.setdefault("MKL_NUM_THREADS","1"); os.environ.setdefault("NUMEXPR_NUM_THREADS","1")
# Summary stacks per frozen RULES (bulge adaptation of muse_psfhalo PR1061
# method). Stack-eligible bright stars = kept AND masked_ok (frozen pixel-
# level isolation gate in 03_measure.py). Inputs: profiles_long.csv,
# stars_measured.csv.
import json
import numpy as np, pandas as pd
OUT="work/muse_bulgehalo"; PIX_AS=0.11; PIX_AREA=PIX_AS**2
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
    print(S.groupby(["kind","kept"]).size())
    elig=set(S[(S.kind=="bright")&(S.kept==True)&(S.masked_ok==True)].star_id)
    print("stack-eligible bright (kept+masked_ok):",len(elig),"of kept",int(((S.kind=='bright')&(S.kept==True)).sum()))
    Pb_all=P[P.kind=="bright"].copy()
    Pb=Pb_all[Pb_all.star_id.isin(elig)].copy()
    off_ids=set(s+"_off" for s in elig)
    Po=P[(P.kind=="offset")&(P.star_id.isin(off_ids))].copy()
    bright_flux={tuple(k):float(np.median(g.psf_flux.values)) for k,g in Pb.groupby(["filt","det"])}
    pooled_flux={tuple(k):float(np.median(g.psf_flux.values)) for k,g in Pb.groupby(["filt"])}
    P2=P.copy(); P2["scale"]=1.0
    m=P2.kind=="faint"
    for idx,r in P2[m].iterrows():
        ref=bright_flux.get((r.filt,int(r.det)), pooled_flux.get((r.filt,),np.nan))
        P2.loc[idx,"scale"]=ref/r.psf_flux if r.psf_flux>0 else np.nan
    P2["mean_scaled"]=P2.mean_njy_pix*P2.scale
    res={}
    res["det"]=stack(Pb, ["filt","det"]) if len(Pb) else pd.DataFrame()
    res["pooled"]=stack(Pb, ["filt"]) if len(Pb) else pd.DataFrame()
    res["pooled_median"]=stack(Pb.assign(mean_njy_pix=lambda d:d.median_njy_pix), ["filt"]) if len(Pb) else pd.DataFrame()
    res["offset"]=stack(Po, ["filt"]) if len(Po) else pd.DataFrame()
    Pf=P2[P2.kind=="faint"].copy(); Pf["mean_njy_pix"]=Pf["mean_scaled"]
    res["faint_scaled"]=stack(Pf, ["filt"]) if len(Pf) else pd.DataFrame()
    res["faint_scaled_det"]=stack(Pf, ["filt","det"]) if len(Pf) else pd.DataFrame()
    for k,df in res.items(): df.to_csv(f"{OUT}/stack_{k}.csv",index=False)
    rows=[]
    for _,r in res["pooled"].iterrows():
        ref=pooled_flux.get((r.filt,),np.nan)
        sb=r.mean_njy_pix_med/PIX_AREA
        rows.append(dict(filt=r.filt,bin=int(r.bin),r_cen_as=r.r_cen_as,mu=float(mu_of(r.mean_njy_pix_med)),sb_njy_arcsec2=float(sb),frac_per_arcsec2=float(sb/ref) if ref else np.nan,median_star_mag=float(31.4-2.5*np.log10(ref)) if ref>0 else np.nan,n_stars=int(r.n_stars)))
    frac=pd.DataFrame(rows); frac.to_csv(f"{OUT}/profile_pooled.csv",index=False)
    drows=[]
    if len(res["det"]):
        detsel=res["det"].copy(); detsel["mu"]=mu_of(detsel.mean_njy_pix_med.values)
        for (filt,bin_),sub in detsel[detsel.bin.isin([6,9,12,15])].groupby(["filt","bin"]):
            v=sub.mu.values.astype(float); v=v[np.isfinite(v)]
            drows.append(dict(filt=filt,bin=int(bin_),r_lo_as=float(EDGES[int(bin_)]*PIX_AS),r_hi_as=float(EDGES[int(bin_)+1]*PIX_AS),n_det_with_nstars_ge2=int((sub.n_stars>=2).sum()),n_det=len(sub),mu_min=float(np.min(v)) if len(v) else np.nan,mu_med=float(np.median(v)) if len(v) else np.nan,mu_max=float(np.max(v)) if len(v) else np.nan))
    pd.DataFrame(drows).to_csv(f"{OUT}/detector_scatter.csv",index=False)
    srows=[]
    if len(Pb):
        par={}
        for filt,g in Pb.groupby("filt"):
            exps=sorted(g.exp.unique())
            for i,e in enumerate(exps): par[(filt,e)]=i%2
        Pb2=Pb.copy(); Pb2["parity"]=[par.get((r.filt,r.exp),0) for r in Pb2.itertuples()]
        for (filt,bin_),sub in Pb2.groupby(["filt","bin"]):
            a=sub[sub.parity==0]; b=sub[sub.parity==1]
            if len(a.star_id.unique())>=3 and len(b.star_id.unique())>=3:
                srows.append(dict(filt=filt,bin=int(bin_),n_even=int(a.star_id.nunique()),n_odd=int(b.star_id.nunique()),mean_even=float(np.median(a.mean_njy_pix)),mean_odd=float(np.median(b.mean_njy_pix)),absdiff_njy_pix=float(abs(np.median(a.mean_njy_pix)-np.median(b.mean_njy_pix)))))
    split=pd.DataFrame(srows); split.to_csv(f"{OUT}/split_half.csv",index=False)
    qa=[]
    for prefix in ("quad","quadrot"):
        devs=[]
        for r in Pb.itertuples():
            if r.bin<4 or not (r.mean_njy_pix>0): continue
            qs=np.array([getattr(r,f"{prefix}{i}") for i in range(4)],float)
            if np.isfinite(qs).all() and qs.mean()>0:
                devs.append(np.sqrt(np.mean(((qs/qs.mean())-1)**2)))
        qa.append(float(np.median(devs)) if devs else np.nan)
    wl={}
    for filt,g in frac.groupby("filt"):
        g=g.sort_values("r_cen_as"); out={}
        for thr in (26.0,27.0,28.0):
            rr=np.nan; mus=g.mu.values; rs=g.r_cen_as.values
            for i in range(1,len(g)):
                if np.isfinite(mus[i]) and np.isfinite(mus[i-1]) and mus[i-1]<thr<=mus[i]:
                    f=(thr-mus[i-1])/(mus[i]-mus[i-1]); rr=float(10**(np.log10(rs[i-1])+f*(np.log10(rs[i])-np.log10(rs[i-1])))); break
            if not np.isfinite(rr) and len(g) and np.isfinite(mus[0]) and mus[0]>=thr: rr=float(rs[0])
            out[f"r_mu{int(thr)}"]=rr
        wl[f"1054_{filt}"]=out
    sat={}
    for kind,g in S.groupby("kind"):
        sat[kind]=dict(n_tested=int(len(g)),n_saturated=int(g.saturated.sum()) if "saturated" in g else 0,n_kept=int(g.kept.sum()) if "kept" in g else 0)
    sat["bright_stack_eligible"]=int(len(elig))
    summ=dict(n_profile_rows=int(len(P)),n_star_rows=int(len(S)),sat_counts=sat,quadrant_rms_aligned=qa[0],quadrant_rms_rotated=qa[1],wing_limit_radii_as=wl,
              n_bright_stars=int(Pb.star_id.nunique()) if len(Pb) else 0,n_faint_stars=int(P[P.kind=="faint"].star_id.nunique()),n_offset_stars=int(Po.star_id.nunique()) if len(Po) else 0,
              n_exposures=int(P.exp.nunique()),profile_pooled={f"1054_{r.filt}_b{int(r.bin)}":dict(r_cen_as=float(r.r_cen_as),mu=float(r.mu),frac=float(r.frac_per_arcsec2)) for r in frac.itertuples()})
    json.dump(summ,open(f"{OUT}/summary.json","w"),indent=1)
    lines=[f"profile rows {len(P)} star rows {len(S)} exposures {P.exp.nunique()}",
           f"bright stack-eligible {summ['n_bright_stars']} faint {summ['n_faint_stars']} offset {summ['n_offset_stars']}",
           f"quadrant RMS aligned {qa[0]:.4f} rotated {qa[1]:.4f}",
           "saturation: "+json.dumps(sat)]
    for k,v in wl.items(): lines.append(f"wing radii {k}: "+json.dumps({kk:(round(vv,2) if vv==vv else None) for kk,vv in v.items()}))
    if len(split) and (split.bin>=12).any(): lines.append(f"split-half median absdiff (nJy/pix) outer bins>=12: {float(split[split.bin>=12].absdiff_njy_pix.median()):.4f}")
    else: lines.append("split-half outer: none")
    open(f"{OUT}/summary.txt","w").write("\n".join(lines)+"\n")
    print("\n".join(lines))
if __name__=="__main__": main()
