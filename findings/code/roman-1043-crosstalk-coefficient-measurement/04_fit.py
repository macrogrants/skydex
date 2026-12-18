import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[v]="1"
import sys, json, numpy as np, pandas as pd
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),"..",".."))
W=os.path.join(ROOT,"work","muse_1043crosstalk")+os.sep
V=pd.read_csv(W+"victim_rows.csv"); S=pd.read_csv(W+"source_flux.csv")
V=V.merge(S[["uid","src_flux02","src_err02","src_flux04"]],on="uid",how="left")
V["shiftmean02"]=(V.flux02A+V.flux02B)/2; V["shiftmean04"]=(V.flux04A+V.flux04B)/2
V["E02"]=V.flux02C-V.shiftmean02; V["E04"]=V.flux04C-V.shiftmean04
V["R02"]=np.where(V.src_flux02>0,V.E02/V.src_flux02,np.nan)
V["R04"]=np.where(V.src_flux04>0,V.E04/V.src_flux04,np.nan)
contam=(V.near_dC<=2.5)&(V.near_aper04C>0.005*V.kron)&(V.near_aper04C>10*V.near_aper04errC)
V["clean"]=(V.ndqC==0)&(V.ndqA==0)&(V.ndqB==0)&(~contam)&V.flux02C.notna()&V.shiftmean02.notna()
V["symclean"]=V.clean&(V.nwithin3_C==0)&(V.nwithin3_A==0)&(V.nwithin3_B==0)
rng=np.random.default_rng(20261214)
def boot_se(vals_dom,vals_coeff):
    return np.nan,np.nan
def stats(g):
    g=g[g.clean]
    out=dict(n_clean=int(len(g)))
    if len(g)==0:
        out.update(DOM=np.nan,SE_DOM=np.nan,PD=np.nan,coeff=np.nan,SE_coeff=np.nan,DOMsym=np.nan,n_sym=0,
                   med_centre=np.nan,med_shift=np.nan,med_shiftA=np.nan,med_shiftB=np.nan,coeff04=np.nan,SE_coeff04=np.nan)
        return out
    vic=g.flux02C.values; sh=g.shiftmean02.values; E=g.E02.values; R=g.R02.values
    ok=np.isfinite(R)
    DOM=float(np.median(vic)-np.median(sh)); PD=float(np.median(E))
    coeff=float(np.nanmedian(R)) if ok.any() else np.nan
    sym=g[g.symclean]; DOMsym=float(np.median(sym.flux02C)-np.median(sym.shiftmean02)) if len(sym) else np.nan
    # bootstrap
    n=len(g); B=400; doms=np.empty(B); coes=np.empty(B); c04=np.empty(B)
    R04=g.R04.values
    for b in range(B):
        idx=rng.integers(0,n,n)
        doms[b]=np.median(vic[idx])-np.median(sh[idx])
        rr=R[idx]; rr=rr[np.isfinite(rr)]; coes[b]=np.median(rr) if len(rr) else np.nan
        r4=R04[idx]; r4=r4[np.isfinite(r4)]; c04[b]=np.median(r4) if len(r4) else np.nan
    out.update(DOM=DOM,SE_DOM=float(np.nanstd(doms)),PD=PD,coeff=coeff,SE_coeff=float(np.nanstd(coes)),
               DOMsym=DOMsym,n_sym=int(len(sym)),med_centre=float(np.median(vic)),med_shift=float(np.median(sh)),
               med_shiftA=float(np.median(g.flux02A)),med_shiftB=float(np.median(g.flux02B)),
               coeff04=float(np.nanmedian(R04)) if np.isfinite(R04).any() else np.nan,SE_coeff04=float(np.nanstd(c04)))
    return out
def gate_pass(st,nmin,nsig=3.0):
    return bool(st["n_clean"]>=nmin and st["DOM"]>0 and st["PD"]>0 and st["coeff"]>0 and
                np.isfinite(st["SE_DOM"]) and st["DOM"]>nsig*st["SE_DOM"] and
                np.isfinite(st["SE_coeff"]) and st["coeff"]>2*st["SE_coeff"] and
                np.isfinite(st["DOMsym"]) and st["DOMsym"]>0)
B=V[(V['sample']=="bright")]
rows=[]
for (sd,vd,mp),g in B.groupby(["src_det","victim_det","mapping"]):
    st=stats(g); st.update(scope="pooled",src_det=int(sd),victim_det=int(vd),mapping=mp,epoch="ALL")
    rows.append(st)
    for ep,ge in g.groupby("epoch"):
        se=stats(ge); se.update(scope="epoch",src_det=int(sd),victim_det=int(vd),mapping=mp,epoch=ep)
        rows.append(se)
P=pd.DataFrame(rows)
# pooling rule per (pair,mapping)
pool={}
for (sd,vd,mp),g in P[P.scope=="epoch"].groupby(["src_det","victim_det","mapping"]):
    g=g.set_index("epoch")
    doms=np.array([g.loc[e,"DOM"] if e in g.index else np.nan for e in ("E1","E2","E3")],float)
    ses=np.array([g.loc[e,"SE_DOM"] if e in g.index else np.nan for e in ("E1","E2","E3")],float)
    coes=np.array([g.loc[e,"coeff"] if e in g.index else np.nan for e in ("E1","E2","E3")],float)
    cse=np.array([g.loc[e,"SE_coeff"] if e in g.index else np.nan for e in ("E1","E2","E3")],float)
    allow=False; chi2=np.nan; p=np.nan
    if np.isfinite(doms).all() and np.isfinite(ses).all() and np.isfinite(coes).all() and np.isfinite(cse).all() and (cse>0).all():
        w=1/cse**2; mean=float(np.sum(w*coes)/np.sum(w)); chi2=float(np.sum(((coes-mean)/cse)**2)); p=float(np.exp(-chi2/2))
        allow=bool((doms>0).all() and (doms>=-2*ses).all() and p>0.01)
    pool[(sd,vd,mp)]=dict(pooling_allowed=allow,epoch_chi2=chi2,epoch_p=p,
                           epoch_DOMs=";".join("%.2f"%d for d in doms),epoch_coeffs=";".join("%.3e"%c for c in coes))
P["pooling_allowed"]=P.apply(lambda r: pool.get((r.src_det,r.victim_det,r.mapping),{}).get("pooling_allowed",False),axis=1)
P["epoch_chi2"]=P.apply(lambda r: pool.get((r.src_det,r.victim_det,r.mapping),{}).get("epoch_chi2",np.nan),axis=1)
P["epoch_p"]=P.apply(lambda r: pool.get((r.src_det,r.victim_det,r.mapping),{}).get("epoch_p",np.nan),axis=1)
P["epoch_DOMs"]=P.apply(lambda r: pool.get((r.src_det,r.victim_det,r.mapping),{}).get("epoch_DOMs",""),axis=1)
P["epoch_coeffs"]=P.apply(lambda r: pool.get((r.src_det,r.victim_det,r.mapping),{}).get("epoch_coeffs",""),axis=1)
P["pass_gate"]=P.apply(lambda r: gate_pass(r.to_dict(),20 if r.scope=="pooled" else 12),axis=1)
P["is_detection"]=P.pass_gate & ((P.scope=="epoch")|P.pooling_allowed)
P.to_csv(W+"coeff_pairs.csv",index=False)
# pooled-by-mapping and splits
def summ(g,label):
    return dict(label=label,**stats(g))
summaries=[]
for mp,g in B.groupby("mapping"): summaries.append(summ(g,f"bright pooled-by-mapping {mp}"))
for ep,g in B.groupby("epoch"):
    for mp,gm in g.groupby("mapping"): summaries.append(summ(gm,f"bright {ep} {mp}"))
for mp,g in B.groupby("mapping"):
    for flt,gf in g.groupby("filt"): summaries.append(summ(gf,f"bright {flt} {mp}"))
for samp in ("mid","faint"):
    for mp,g in V[V['sample']==samp].groupby("mapping"): summaries.append(summ(g,f"{samp} {mp}"))
for sat,g in B.groupby("saturated_cat"):
    for mp,gm in g.groupby("mapping"): summaries.append(summ(gm,f"bright saturated={sat} {mp}"))
# through-origin slope pooled-by-mapping (bright clean)
slopes={}
for mp,g in B[B.clean].groupby("mapping"):
    gg=g[(g.src_flux02>0)&np.isfinite(g.E02)]
    x=gg.src_flux02.values; y=gg.E02.values
    slope=float(np.sum(x*y)/np.sum(x*x)); bs=[]
    for b in range(400):
        idx=rng.integers(0,len(gg),len(gg)); bs.append(np.sum(x[idx]*y[idx])/np.sum(x[idx]*x[idx]))
    slopes[mp]=dict(slope=slope,se=float(np.std(bs)),n=int(len(gg)))
SM=pd.DataFrame(summaries); SM["pass_gate"]=SM.apply(lambda r: gate_pass(r.to_dict(),20),axis=1)
SM.to_csv(W+"coeff_summary.csv",index=False)
det=P[P.is_detection]
pooled_det=P[(P.scope=="pooled")&P.is_detection]; epoch_det=P[(P.scope=="epoch")&P.is_detection]
frac_pool=float(P[P.scope=="pooled"].pooling_allowed.mean()) if len(P) else np.nan
# stability descriptives
epP=P[P.scope=="epoch"]
sign_agree=0; tot=0
for _,g in epP.groupby(["src_det","victim_det","mapping"]):
    if len(g)==3: tot+=1; sign_agree+=int((g.DOM>0).all() or (g.DOM<0).all())
summary=dict(n_victim_rows=int(len(V)),n_source_targets=int(len(S)),
  n_bright_rows=int(len(B)),n_clean_bright=int(B.clean.sum()),
  n_pairs_mappings=int(len(P[P.scope=="pooled"])),
  n_pooled_detections=int(len(pooled_det)),n_epoch_detections=int(len(epoch_det)),
  n_pooling_allowed=int(P[P.scope=="pooled"].pooling_allowed.sum()),frac_pooling_allowed=frac_pool,
  sign_agree_pairs=sign_agree,sign_agree_total=tot,
  slopes=slopes,
  det_list=[dict(src_det=int(r.src_det),victim_det=int(r.victim_det),mapping=r.mapping,epoch=r.epoch,
                 n=int(r.n_clean),DOM=float(r.DOM),SE_DOM=float(r.SE_DOM),coeff=float(r.coeff),SE_coeff=float(r.SE_coeff)) for r in det.itertuples()])
json.dump(summary,open(W+"summary.json","w"),indent=1)
L=[]
P_ = lambda s:(L.append(s),print(s))
P_(f"victim rows={len(V)} source targets={len(S)} bright rows={len(B)} clean bright={int(B.clean.sum())} symclean bright={int(B.symclean.sum())}")
P_("(pair,mapping) pooled groups=%d; pooling allowed=%d (%.3f); all-3-epoch DOM same sign=%d/%d"%(len(P[P.scope=='pooled']),summary['n_pooling_allowed'],frac_pool,sign_agree,tot))
P_("pooled detections=%d epoch detections=%d"%(len(pooled_det),len(epoch_det)))
if len(det): P_(det[["scope","epoch","src_det","victim_det","mapping","n_clean","DOM","SE_DOM","PD","coeff","SE_coeff","DOMsym"]].to_string(index=False))
P_("\npooled-by-mapping / splits (bright):")
cols=["label","n_clean","DOM","SE_DOM","PD","coeff","SE_coeff","DOMsym","n_sym","med_centre","med_shift","med_shiftA","med_shiftB","coeff04","pass_gate"]
P_(SM[cols].to_string(index=False,float_format=lambda v: "%.3e"%v if abs(v)<0.01 and v!=0 else "%.2f"%v))
P_("\nslope through origin by mapping:")
for mp,s in slopes.items(): P_(f"  {mp}: slope={s['slope']:.3e} +/- {s['se']:.3e} n={s['n']}")
P_("\ncoeff quartiles per mapping (pooled bright, clean):")
for mp,g in B[B.clean].groupby("mapping"):
    r=g.R02.values; r=r[np.isfinite(r)]
    P_(f"  {mp}: median {np.median(r):.3e} 16-84% {np.quantile(r,0.16):.3e}..{np.quantile(r,0.84):.3e} 2.5-97.5% {np.quantile(r,0.025):.3e}..{np.quantile(r,0.975):.3e}")
P_("\nper-pair pooled table (src victim mapping n DOM SE_DOM PD coeff SE_coeff DOMsym pooling_allowed pass_gate is_detection epoch_DOMs epoch_coeffs):")
PP=P[P.scope=="pooled"].sort_values(["mapping","src_det","victim_det"])
for r in PP.itertuples():
    P_("%2d %2d %-8s n=%d DOM=%.2f SE=%.2f PD=%.2f coeff=%.3e SEc=%.3e DOMsym=%s pool=%s pass=%s det=%s epochs_DOM=%s epochs_coeff=%s"%(
        r.src_det,r.victim_det,r.mapping,r.n_clean,r.DOM,r.SE_DOM,r.PD,r.coeff,r.SE_coeff,
        ("%.2f"%r.DOMsym if np.isfinite(r.DOMsym) else "nan"),r.pooling_allowed,r.pass_gate,r.is_detection,r.epoch_DOMs,r.epoch_coeffs))
open(W+"coeff_tables.txt","w").write("\n".join(L)+"\n")
print("DONE fit")
