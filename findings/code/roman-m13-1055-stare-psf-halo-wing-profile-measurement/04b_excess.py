import os
os.environ.setdefault("OMP_NUM_THREADS","1"); os.environ.setdefault("OPENBLAS_NUM_THREADS","1")
os.environ.setdefault("MKL_NUM_THREADS","1"); os.environ.setdefault("NUMEXPR_NUM_THREADS","1")
# Reporting amendment script (frozen in RULES at freeze time, unlike the
# post-hoc psfhalo amendment): bright-minus-offset excess per bin for
# (filt,visit) pooled and for F146 radial strata (visits pooled); inner-only
# (bins<=6) wing crossings on the excess; per-group saturation counts.
import json
import numpy as np, pandas as pd
OUT="work/muse_m13halo"; PIX_AS=0.11; PIX_AREA=PIX_AS**2
def mu_of(v):
    v=np.asarray(v,float)/PIX_AREA
    return np.where(v>0,31.4-2.5*np.log10(np.where(v>0,v,np.nan)),np.nan)
def excess_table(pooled, off, keys):
    rows=[]; mrg=pooled.merge(off,on=keys+["bin","r_lo_as","r_hi_as","r_cen_as"],suffixes=("_b","_o"),how="left")
    for r in mrg.itertuples():
        rec={k:getattr(r,k) for k in keys}; b=int(r.bin)
        exc=float(r.mean_njy_pix_med_b-r.mean_njy_pix_med_o) if np.isfinite(r.mean_njy_pix_med_o) else np.nan
        rec.update(bin=b,r_cen_as=float(r.r_cen_as),bright_mean=float(r.mean_njy_pix_med_b),bright_median=float(r.median_njy_pix_med_b),
                   offset_mean=float(r.mean_njy_pix_med_o) if np.isfinite(r.mean_njy_pix_med_o) else np.nan,
                   excess_over_offset=exc,mu_bright=float(mu_of(r.mean_njy_pix_med_b)),
                   mu_excess=float(mu_of(exc)) if exc==exc else np.nan,
                   n_bright=int(r.n_stars_b),n_offset=int(r.n_stars_o) if np.isfinite(r.n_stars_o) else 0)
        rows.append(rec)
    return pd.DataFrame(rows)
def crossings(g):
    out={}
    for col,lab in (("mu_bright","bright"),("mu_excess","excess")):
        sub=g[g.bin<=6].sort_values("r_cen_as")
        for thr in (26.0,27.0,28.0):
            rr=None; mus=sub[col].values; rs=sub.r_cen_as.values
            if len(mus) and np.isfinite(mus[0]) and mus[0]>=thr: rr=float(rs[0])
            else:
                for i in range(1,len(sub)):
                    if np.isfinite(mus[i]) and np.isfinite(mus[i-1]) and mus[i-1]<thr<=mus[i]:
                        f=(thr-mus[i-1])/(mus[i]-mus[i-1]); rr=float(10**(np.log10(rs[i-1])+f*(np.log10(rs[i])-np.log10(rs[i-1])))); break
            out[f"{lab}_r_mu{int(thr)}"]=rr
    return out
def main():
    P=pd.read_csv(f"{OUT}/profiles_long.csv"); S=pd.read_csv(f"{OUT}/stars_measured.csv")
    pooled=pd.read_csv(f"{OUT}/stack_pooled.csv"); off=pd.read_csv(f"{OUT}/stack_offset.csv")
    ex=excess_table(pooled,off,["filt","visit"]); ex.to_csv(f"{OUT}/stack_excess_over_offset.csv",index=False)
    rp=pd.read_csv(f"{OUT}/stack_f146_radial_pooledvisits.csv"); ro=pd.read_csv(f"{OUT}/stack_f146_radial_offset.csv")
    rex=excess_table(rp,ro,["radial_stratum"]); rex.to_csv(f"{OUT}/stack_f146_radial_excess.csv",index=False)
    # Tier B / C excess (Amendment A1)
    try:
        bpool=pd.read_csv(f"{OUT}/stack_brightB.csv"); boff=pd.read_csv(f"{OUT}/stack_offsetB.csv")
        bex=excess_table(bpool,boff,["filt","visit"]); bex.to_csv(f"{OUT}/stack_brightB_excess.csv",index=False)
    except Exception: bex=pd.DataFrame()
    try:
        cpool=pd.read_csv(f"{OUT}/stack_brightC.csv"); coff=pd.read_csv(f"{OUT}/stack_offsetC.csv")
        cex=excess_table(cpool,coff,["filt","visit"]); cex.to_csv(f"{OUT}/stack_brightC_excess.csv",index=False)
    except Exception: cex=pd.DataFrame()
    wl={}
    for (filt,visit),g in ex.groupby(["filt","visit"]): wl[f"{filt}_{visit}"]=crossings(g)
    wl_rad={}
    for s,g in rex.groupby("radial_stratum"): wl_rad[str(s)]=crossings(g)
    counts={}
    for (filt,visit),g in S[S.kind=="bright"].groupby(["filt","visit"]):
        counts[f"{filt}_{visit}"]=dict(n_tested=int(len(g)),n_saturated=int(g.saturated.sum()),n_kept=int(g.kept.sum()))
    counts_rad={}
    S146=S[(S.kind=="bright")&(S.filt=="F146")]
    for s,g in S146.groupby("radial_stratum"):
        counts_rad[str(s)]=dict(n_tested=int(len(g)),n_saturated=int(g.saturated.sum()),n_kept=int(g.kept.sum()))
    wlB={}
    if len(bex):
        for (filt,visit),g in bex.groupby(["filt","visit"]): wlB[f"{filt}_{visit}"]=crossings(g)
    wlC={}
    if len(cex):
        for (filt,visit),g in cex.groupby(["filt","visit"]): wlC[f"{filt}_{visit}"]=crossings(g)
    summ2=dict(wing_radii_inner=wl,wing_radii_inner_f146_radial=wl_rad,wing_radii_inner_tierB=wlB,wing_radii_inner_tierCcore=wlC,group_counts=counts,f146_radial_counts=counts_rad)
    json.dump(summ2,open(f"{OUT}/summary2.json","w"),indent=1)
    lines=[]
    for k,v in wl.items(): lines.append(f"{k}: "+json.dumps(v))
    for k,v in wl_rad.items(): lines.append(f"F146rad {k}: "+json.dumps(v))
    for k,v in wlB.items(): lines.append(f"tierB {k}: "+json.dumps(v))
    for k,v in wlC.items(): lines.append(f"tierCcore {k}: "+json.dumps(v))
    for k,v in counts.items(): lines.append(f"{k}: {v}")
    for k,v in counts_rad.items(): lines.append(f"F146rad-count {k}: {v}")
    for (filt,visit) in [("F146","visit01"),("F146","visit02")]:
        g=ex[(ex.filt==filt)&(ex.visit==visit)]
        for b in (9,12,15):
            r=g[g.bin==b]
            if len(r): lines.append(f"excess {filt} {visit} bin{b}: bright={float(r.bright_mean.iloc[0]):.3f} offset={float(r.offset_mean.iloc[0]):.3f} excess={float(r.excess_over_offset.iloc[0]):.3f} nJy/pix")
    for s,g in rex.groupby("radial_stratum"):
        for b in (6,9,12,15):
            r=g[g.bin==b]
            if len(r): lines.append(f"F146rad-excess {s} bin{b}: bright={float(r.bright_mean.iloc[0]):.3f} offset={float(r.offset_mean.iloc[0]):.3f} excess={float(r.excess_over_offset.iloc[0]):.3f} nJy/pix n={int(r.n_bright.iloc[0])}")
    open(f"{OUT}/summary2.txt","w").write("\n".join(lines)+"\n"); print("\n".join(lines))
if __name__=="__main__": main()
