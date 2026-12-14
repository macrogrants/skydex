import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[v]="1"
import json
import numpy as np, pandas as pd
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),"..",".."))
W=os.path.join(ROOT,"work","muse_1061crosstalk")+os.sep
M=pd.read_csv(W+"measurements.csv")
rng=np.random.default_rng(20261214)
M["shiftmean02"]=(M.shA02+M.shB02)/2
M["E02"]=M.vic02-M["shiftmean02"]
M["shiftmean04"]=(M.shA04+M.shB04)/2
M["E04"]=M.vic04-M["shiftmean04"]
M["R02"]=M.E02/M.src02
M["R04"]=M.E04/M.src04
M["contaminated"]=(M.vic_cen_dist<=2.5)&(M.vic_cen_aper04>0.005*M.kron)&(M.vic_cen_aper04>10*M.vic_cen_aper04_err)
M["clean"]=M.inbounds&(M.vic_dq02==0)&(M.shA_dq02==0)&(M.shB_dq02==0)&(~M.contaminated)&(M.src02>0)&np.isfinite(M.E02)
M["symclean"]=M.clean&(M.vic_cen_dist>3)&(M.vic_shA_dist>3)&(M.vic_shB_dist>3)
def stats(g):
    v=g.vic02.values; s=g["shiftmean02"].values; e=g.E02.values; r=g.R02.values
    dom=float(np.median(v)-np.median(s)) if len(g) else np.nan
    if len(g)>=2:
        idx=rng.integers(0,len(g),(400,len(g)))
        se_dom=float(np.std(np.median(v[idx],axis=1)-np.median(s[idx],axis=1)))
        se_c=float(np.std(np.median(r[idx],axis=1)))
        se_e=float(np.std(np.median(e[idx],axis=1)))
    else: se_dom=se_c=se_e=np.nan
    sym=g[g.symclean]
    dom_sym=float(np.median(sym.vic02)-np.median(sym["shiftmean02"])) if len(sym) else np.nan
    return dict(n=len(g),n_sym=len(sym),dom=dom,se_dom=se_dom,paired_med=float(np.median(e)) if len(g) else np.nan,se_paired=se_e,
        coeff=float(np.median(r)) if len(g) else np.nan,se_coeff=se_c,dom_sym=dom_sym,
        vic_med=float(np.median(v)) if len(g) else np.nan,shift_med=float(np.median(s)) if len(g) else np.nan,
        src_med=float(np.median(g.src02)) if len(g) else np.nan)
def gate(st):
    return bool(st["n"]>=20 and np.isfinite(st["dom"]) and st["dom"]>0 and st["paired_med"]>0 and st["coeff"]>0
        and st["dom"]>3*st["se_dom"] and st["coeff"]>2*st["se_coeff"] and st["dom_sym"]>0)
def grp(df,keys,label):
    out=[]
    for kv,g in df.groupby(keys,dropna=False):
        st=stats(g[g.clean]); st["gate"]=gate(st)
        if not isinstance(kv,tuple): kv=(kv,)
        for k,val in zip(keys,kv): st[k]=val
        st["group"]=label; out.append(st)
    return pd.DataFrame(out)
bright=M[M["sample"]=="bright"]
pairs=grp(bright,["src_det","vic_det","mapping"],"pair")
by_map=grp(bright,["mapping"],"pooled_mapping")
by_filt=grp(bright,["filt","mapping"],"per_filter")
pairs_by_filt=grp(bright,["src_det","vic_det","mapping","filt"],"pair_by_filter")
by_half=grp(bright,["half","mapping"],"per_half")
by_sel=grp(bright,["sel_idx","mapping"],"per_sel")
by_ab=grp(M,["sample","mapping"],"per_sample")
bright2=bright.copy(); bright2["satbin"]=np.where(bright2.saturated_cat|bright2.src_sat_pix,"sat","unsat")
bright2["abbin"]=pd.cut(bright2.ab_kron,[-np.inf,15,16],labels=["<15","15-16"])
by_sat=grp(bright2,["satbin","mapping"],"per_sat")
by_abbin=grp(bright2,["abbin","mapping"],"per_abbin_bright")
def stats04(g):
    e=g.E04.values; r=g.R04.values
    dom=float(np.median(g.vic04)-np.median(g["shiftmean04"])) if len(g) else np.nan
    if len(g)>=2:
        idx=rng.integers(0,len(g),(400,len(g)))
        se=float(np.std(np.median(g.vic04.values[idx],axis=1)-np.median(g["shiftmean04"].values[idx],axis=1)))
        sec=float(np.std(np.median(r[idx],axis=1)))
    else: se=sec=np.nan
    return dict(n=len(g),dom04=dom,se_dom04=se,coeff04=float(np.median(r)) if len(g) else np.nan,se_coeff04=sec)
o04=[]
for mv,g in bright.groupby("mapping"):
    st=stats04(g[g.clean]); st["mapping"]=mv; o04.append(st)
o04=pd.DataFrame(o04)
pairs.to_csv(W+"pairs.csv",index=False)
pairs_by_filt.to_csv(W+"pairs_by_filter.csv",index=False)
allgrp=pd.concat([by_map,by_filt,by_half,by_sel,by_ab,by_sat,by_abbin],ignore_index=True)
allgrp.to_csv(W+"groups.csv",index=False); o04.to_csv(W+"aper04_pooled.csv",index=False)
ndet=int(pairs.gate.sum()); ntest=int(((pairs.n>=20)).sum())
detpairs=pairs[pairs.gate].sort_values("coeff",ascending=False)
ndet_pf=int(pairs_by_filt.gate.sum()); n20_pf=int((pairs_by_filt.n>=20).sum())
cl=bright[bright.clean]
shiftmed=float(np.median(cl["shiftmean02"])); vicmed=float(np.median(cl.vic02))
summ=dict(n_rows=len(M),n_targets=int(M.tid.nunique()),n_clean_bright=int(((M["sample"]=="bright")&M.clean).sum()),
  n_pair_tests=int(len(pairs)),n_pair_tests_n20=ntest,n_pair_detections=ndet,
  n_pairfilt_tests=int(len(pairs_by_filt)),n_pairfilt_n20=n20_pf,n_pairfilt_detections=ndet_pf,
  det_by_mapping=(detpairs.groupby("mapping").size().to_dict() if ndet else {}),
  pairs_with_any_detection=int(detpairs.groupby(["src_det","vic_det"]).ngroups) if ndet else 0,
  pooled_shift_med=shiftmed,pooled_vic_med=vicmed,
  by_mapping={str(r.mapping):dict(n=int(r.n),dom=float(r.dom),se_dom=float(r.se_dom),coeff=float(r.coeff),se_coeff=float(r.se_coeff),gate=bool(r.gate)) for r in by_map.itertuples()},
  aper04={str(r.mapping):dict(coeff04=float(r.coeff04),se_coeff04=float(r.se_coeff04),dom04=float(r.dom04)) for r in o04.itertuples()})
json.dump(summ,open(W+"summary.json","w"),indent=1)
lines=[]
def fmt(st):
    return f"n={int(st['n'])} DOM={st['dom']:.1f}+/-{st['se_dom']:.1f} paired={st['paired_med']:.1f} coeff={st['coeff']:.3e}+/-{st['se_coeff']:.1e} DOMsym={st['dom_sym']:.1f} gate={st['gate']}"
lines.append("### Pooled by mapping (bright, clean)")
for r in by_map.itertuples(): lines.append(f"{r.mapping}: "+fmt(r._asdict() if hasattr(r,'_asdict') else dict(n=r.n,dom=r.dom,se_dom=r.se_dom,paired_med=r.paired_med,coeff=r.coeff,se_coeff=r.se_coeff,dom_sym=r.dom_sym,gate=r.gate)))
lines.append("\n### aper04 secondary pooled by mapping")
for r in o04.itertuples(): lines.append(f"{r.mapping}: n={int(r.n)} DOM04={r.dom04:.1f}+/-{r.se_dom04:.1f} coeff04={r.coeff04:.3e}+/-{r.se_coeff04:.1e}")
for lab,df,keys in [("per filter",by_filt,["filt","mapping"]),("per half",by_half,["half","mapping"]),
                    ("per sel_idx",by_sel,["sel_idx","mapping"]),("controls by sample",by_ab,["sample","mapping"]),
                    ("saturation split",by_sat,["satbin","mapping"]),("bright AB bins",by_abbin,["abbin","mapping"])]:
    lines.append(f"\n### {lab} (bright primary unless stated)")
    for _,r in df.sort_values(keys).iterrows():
        lines.append(" ".join(f"{k}={r[k]}" for k in keys)+": "+fmt(r.to_dict()))
lines.append(f"\n### Per-pair detections: {ndet} of {len(pairs)} pair-mapping groups (n>=20: {ntest}); pairs with any mapping passing: {summ['pairs_with_any_detection']}")
if ndet:
    for _,r in detpairs.iterrows():
        lines.append(f"src wfi{int(r.src_det):02d} -> vic wfi{int(r.vic_det):02d} {r.mapping}: "+fmt(r.to_dict()))
else:
    lines.append("(none pass the frozen gate; all pair coefficients are bracketed limits in pairs.csv / bundled pairs section)")
lines.append(f"\n### Per-pair-by-filter groups: {ndet_pf} detections of {len(pairs_by_filt)} groups (n>=20: {n20_pf}); compact lines for groups with n>=1 (columns: src vic mapping filt n coeff se_coeff DOM gate)")
for _,r in pairs_by_filt[pairs_by_filt.n>=1].sort_values(["src_det","vic_det","mapping","filt"]).iterrows():
    lines.append(f"{int(r.src_det):02d} {int(r.vic_det):02d} {r.mapping} {r.filt} {int(r.n)} {r.coeff:.3e} {r.se_coeff:.1e} {r.dom:.1f} {r.gate}")
lines.append("\n### Per-pair coefficient table (all 1224 groups, condensed: src vic mapping n coeff se gate)")
for _,r in pairs.sort_values(["src_det","vic_det","mapping"]).iterrows():
    lines.append(f"wfi{int(r.src_det):02d} wfi{int(r.vic_det):02d} {r.mapping} n={int(r.n)} coeff={r.coeff:.3e} se={r.se_coeff:.1e} DOM={r.dom:.1f} gate={r.gate}")
lines.append(f"\n### Counts: rows={len(M)} targets={M.tid.nunique()} clean_bright_rows={summ['n_clean_bright']} pooled shifted med={shiftmed:.1f} nJy pooled vic med={vicmed:.1f} nJy")
txt="\n".join(lines)+"\n"
open(W+"tables.txt","w").write(txt)
assert len(txt.encode())<490000, len(txt.encode())
print("\n".join(lines[:60])); print(f"DONE fit detections={ndet}/{len(pairs)} pairfilt_det={ndet_pf}/{len(pairs_by_filt)} tables_bytes={len(txt.encode())}")
