import os
os.environ.setdefault("OMP_NUM_THREADS","1"); os.environ.setdefault("OPENBLAS_NUM_THREADS","1")
os.environ.setdefault("MKL_NUM_THREADS","1"); os.environ.setdefault("NUMEXPR_NUM_THREADS","1")
# Reporting (frozen in RULES.md): bright-minus-offset pooled excess per bin
# (control annuli), inner-annulus (bins 4-6) quadrant RMS aligned vs rotated,
# inner-only wing-crossing radii, per-group saturation/kept/masked counts.
# Identical inputs to 04_summary; no new pixel measurements. Groups are
# (prog,texp_class,filt); exposure-time classes are never pooled.
import json
import numpy as np, pandas as pd
OUT="work/muse_ecliptichalo"; PIX_AS=0.11; PIX_AREA=PIX_AS**2
GRP=["prog","texp_class","filt"]
def mu_of(v):
    v=np.asarray(v,float)/PIX_AREA
    return np.where(v>0,31.4-2.5*np.log10(np.where(v>0,v,np.nan)),np.nan)
def main():
    P=pd.read_csv(f"{OUT}/profiles_long.csv",dtype={"prog":str,"texp_class":str,"exp":str,"filt":str}); S=pd.read_csv(f"{OUT}/stars_measured.csv",dtype={"prog":str,"texp_class":str,"exp":str,"filt":str})
    pooled=pd.read_csv(f"{OUT}/stack_pooled.csv",dtype={"prog":str,"texp_class":str,"filt":str}); off=pd.read_csv(f"{OUT}/stack_offset.csv",dtype={"prog":str,"texp_class":str,"filt":str})
    rows=[]
    mrg=pooled.merge(off,on=GRP+["bin","r_lo_as","r_hi_as","r_cen_as"],suffixes=("_b","_o"),how="left")
    for r in mrg.itertuples():
        exc=float(r.mean_njy_pix_med_b-r.mean_njy_pix_med_o) if np.isfinite(r.mean_njy_pix_med_o) else np.nan
        rows.append(dict(prog=r.prog,texp_class=r.texp_class,filt=r.filt,bin=int(r.bin),r_cen_as=float(r.r_cen_as),bright_mean=float(r.mean_njy_pix_med_b),bright_median=float(r.median_njy_pix_med_b),offset_mean=float(r.mean_njy_pix_med_o) if np.isfinite(r.mean_njy_pix_med_o) else np.nan,offset_median=float(r.median_njy_pix_med_o) if np.isfinite(r.median_njy_pix_med_o) else np.nan,excess_over_offset=exc,mu_bright=float(mu_of(r.mean_njy_pix_med_b)),mu_excess=float(mu_of(exc)) if exc==exc else np.nan,n_bright=int(r.n_stars_b),n_offset=int(r.n_stars_o) if np.isfinite(r.n_stars_o) else 0))
    ex=pd.DataFrame(rows); ex.to_csv(f"{OUT}/stack_excess_over_offset.csv",index=False)
    elig=set(S[(S.kind=="bright")&(S.kept==True)&(S.masked_ok==True)].star_id)
    B=P[(P.kind=="bright")&(P.star_id.isin(elig))]
    qa={}
    for prefix in ("quad","quadrot"):
        devs=[]
        for r in B.itertuples():
            if int(r.bin) not in (4,5,6) or not (r.mean_njy_pix>0): continue
            qs=np.array([getattr(r,f"{prefix}{i}") for i in range(4)],float)
            if np.isfinite(qs).all() and qs.mean()>0: devs.append(np.sqrt(np.mean(((qs/qs.mean())-1)**2)))
        qa[prefix]=float(np.median(devs)) if devs else None
        qa[prefix+"_n"]=int(len(devs))
    wl={}
    for keys,g in ex.groupby(GRP):
        prog,tc,filt=keys; g=g.sort_values("r_cen_as"); out={}
        for col,lab in (("mu_bright","bright"),("mu_excess","excess")):
            sub=g[g.bin<=6]
            for thr in (26.0,27.0,28.0):
                rr=None; mus=sub[col].values; rs=sub.r_cen_as.values
                if len(mus) and np.isfinite(mus[0]) and mus[0]>=thr: rr=float(rs[0])
                else:
                    for i in range(1,len(sub)):
                        if np.isfinite(mus[i]) and np.isfinite(mus[i-1]) and mus[i-1]<thr<=mus[i]:
                            f=(thr-mus[i-1])/(mus[i]-mus[i-1]); rr=float(10**(np.log10(rs[i-1])+f*(np.log10(rs[i])-np.log10(rs[i-1])))); break
                out[f"{lab}_r_mu{int(thr)}"]=rr
        wl[f"{prog}_{tc}_{filt}"]=out
    counts={}
    for keys,g in S[S.kind=="bright"].groupby(GRP):
        counts[f"{keys[0]}_{keys[1]}_{keys[2]}"]=dict(n_tested=int(len(g)),n_saturated=int(g.saturated.sum()),n_kept=int(g.kept.sum()),n_masked_ok=int((g.masked_ok==True).sum()),n_offset_ok=int((g.offset_ok==True).sum()))
    summ2=dict(quadrant_rms_inner_aligned=qa.get("quad"),quadrant_rms_inner_rotated=qa.get("quadrot"),quadrant_inner_n=qa.get("quad_n"),wing_radii_inner=wl,group_counts=counts)
    json.dump(summ2,open(f"{OUT}/summary2.json","w"),indent=1)
    lines=[f"quadrant inner (bins4-6) aligned {qa.get('quad')} rotated {qa.get('quadrot')} n={qa.get('quad_n')}"]
    for k,v in wl.items(): lines.append(f"{k}: "+json.dumps(v))
    for k,v in counts.items(): lines.append(f"{k}: {v}")
    for keys,g0 in ex.groupby(GRP):
        prog,tc,filt=keys
        for b in (9,12,15):
            r=g0[g0.bin==b]
            if len(r): lines.append(f"excess {prog} {tc} {filt} bin{b}: bright={float(r.bright_mean.iloc[0]):.3f} offset={float(r.offset_mean.iloc[0]):.3f} excess={float(r.excess_over_offset.iloc[0]):.3f} nJy/pix")
    open(f"{OUT}/summary2.txt","w").write("\n".join(lines)+"\n")
    print("\n".join(lines))
if __name__=="__main__": main()
