import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[v]="1"
import sys, json
import numpy as np, pandas as pd
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),"..",".."))
W=os.path.join(ROOT,"work","muse_commissioningcrosstalk")+os.sep
M=pd.read_csv(W+"measurements.csv")
M["prog"]=M["prog"].astype(str)
rng=np.random.default_rng(20261214)
M["shiftmean02"]=(M.shA02+M.shB02)/2
M["E02"]=M.vic02-M["shiftmean02"]
M["shiftmean04"]=(M.shA04+M.shB04)/2
M["E04"]=M.vic04-M["shiftmean04"]
M["R02"]=M.E02/M.src02
M["R04"]=M.E04/M.src04
M["Rpeak"]=(M.vic_peak-(M.shA02.values*0+M.vic_peak.values*0))/M.src_peak if "src_peak" in M else np.nan
M["contaminated"]=(M.vic_cen_dist<=2.5)&(M.vic_cen_aper04>0.005*M.kron)&(M.vic_cen_aper04>10*M.vic_cen_aper04_err)
M["clean"]=M.inbounds&(M.vic_dq02==0)&(M.shA_dq02==0)&(M.shB_dq02==0)&(~M.contaminated)&(M.src02>0)&np.isfinite(M.E02)
M["symclean"]=M.clean&(M.vic_cen_dist>3)&(M.vic_shA_dist>3)&(M.vic_shB_dist>3)
M["prog_all"]="ALL"
def stats(g):
    v=g.vic02.values; s=g["shiftmean02"].values; e=g.E02.values; r=g.R02.values
    dom=float(np.median(v)-np.median(s)) if len(g) else np.nan
    idx=rng.integers(0,len(g),(400,len(g))) if len(g)>=2 else None
    if idx is not None:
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
bright=M[M["sample"]=="bright"].copy()
pairs=grp(bright,["prog","src_det","vic_det","mapping"],"pair_prog")
pairs_all=grp(bright.assign(prog="ALL"),["src_det","vic_det","mapping"],"pair_alldeep")
pairs_all["prog"]="ALL"
by_map=grp(bright,["prog","mapping"],"pooled_mapping_prog")
by_map_all=grp(bright.assign(prog="ALL"),["mapping"],"pooled_mapping_alldeep"); by_map_all["prog"]="ALL"
by_filt=grp(bright,["prog","filt","mapping"],"per_filter")
by_sample=grp(M,["prog","sample","mapping"],"per_sample_prog")
by_sample_all=grp(M.assign(prog="ALL"),["sample","mapping"],"per_sample_alldeep"); by_sample_all["prog"]="ALL"
bright2=bright.copy(); bright2["satbin"]=np.where(bright2.saturated_cat|bright2.src_sat_pix,"sat","unsat")
bright2["abbin"]=pd.cut(bright2.ab_kron,[-np.inf,15,16,np.inf],labels=["<15","15-16","16-17"])
by_sat=grp(bright2,["prog","satbin","mapping"],"per_sat")
by_abbin=grp(bright2,["prog","abbin","mapping"],"per_abbin_bright")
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
for (pr,mv),g in bright.groupby(["prog","mapping"]):
    st=stats04(g[g.clean]); st["prog"]=pr; st["mapping"]=mv; o04.append(st)
o04=pd.DataFrame(o04)
pairs_full=pd.concat([pairs,pairs_all],ignore_index=True)
pairs_full.to_csv(W+"pairs.csv",index=False)
pairs.to_csv(W+"pairs_byprog.csv",index=False)
allgrp=pd.concat([by_map,by_map_all,by_filt,by_sample,by_sample_all,by_sat,by_abbin],ignore_index=True)
allgrp.to_csv(W+"groups.csv",index=False); o04.to_csv(W+"aper04_pooled.csv",index=False)
ndet=int(pairs.gate.sum()); ndet_all=int(pairs_all.gate.sum()); ntest=int((pairs.n>=20).sum())
detpairs=pairs[pairs.gate].sort_values("coeff",ascending=False)
detall=pairs_all[pairs_all.gate].sort_values("coeff",ascending=False)
cl=bright[bright.clean]
shiftmed=float(np.median(cl["shiftmean02"])); vicmed=float(np.median(cl.vic02))
def bmap(df):
    return {f"{r.prog}_{r.mapping}":dict(prog=str(r.prog),n=int(r.n),dom=float(r.dom),se_dom=float(r.se_dom),coeff=float(r.coeff),se_coeff=float(r.se_coeff),gate=bool(r.gate)) for r in df.itertuples()}
summ=dict(n_rows=len(M),n_targets=int(M.tid.nunique()),n_clean_bright=int(((M["sample"]=="bright")&M.clean).sum()),
  n_pair_tests_prog=int(len(pairs)),n_pair_tests_prog_n20=ntest,n_pair_detections_prog=ndet,
  n_pair_detections_alldeep=ndet_all,
  det_by_prog_mapping=({str(k):int(v) for k,v in detpairs.groupby(["prog","mapping"]).size().items()} if ndet else {}),
  pairs_with_any_detection=int(detpairs.groupby(["prog","src_det","vic_det"]).ngroups) if ndet else 0,
  pooled_shift_med=shiftmed,pooled_vic_med=vicmed,
  by_mapping_prog=bmap(by_map), by_mapping_alldeep=bmap(by_map_all),
  by_prog_n20=pairs.groupby("prog").apply(lambda g:int((g.n>=20).sum()),include_groups=False).to_dict(),
  by_prog_det=pairs.groupby("prog").apply(lambda g:int(g.gate.sum()),include_groups=False).to_dict(),
  aper04={str(r.mapping)+"_"+str(r.prog):dict(coeff04=float(r.coeff04),se_coeff04=float(r.se_coeff04),dom04=float(r.dom04),n=int(r.n)) for r in o04.itertuples()} if len(o04) else {})
json.dump(summ,open(W+"summary.json","w"),indent=1)
lines=[]
def fmt(st):
    return f"n={int(st['n'])} DOM={st['dom']:.1f}+/-{st['se_dom']:.1f} paired={st['paired_med']:.1f} coeff={st['coeff']:.3e}+/-{st['se_coeff']:.1e} DOMsym={st['dom_sym']:.1f} gate={st['gate']}"
lines.append("### Pooled by mapping and program (bright, clean)")
for _,r in by_map.sort_values(["prog","mapping"]).iterrows(): lines.append(f"{r.prog} {r.mapping}: "+fmt(r.to_dict()))
lines.append("### Pooled by mapping, all deep programs")
for _,r in by_map_all.sort_values(["mapping"]).iterrows(): lines.append(f"ALL {r.mapping}: "+fmt(r.to_dict()))
lines.append("\n### aper04 secondary pooled by program/mapping")
for _,r in o04.sort_values(["prog","mapping"]).iterrows(): lines.append(f"{r.prog} {r.mapping}: n={int(r.n)} DOM04={r.dom04:.1f}+/-{r.se_dom04:.1f} coeff04={r.coeff04:.3e}+/-{r.se_coeff04:.1e}")
for lab,df,keys in [("per filter",by_filt,["prog","filt","mapping"]),("controls by sample (per program)",by_sample,["prog","sample","mapping"]),
                    ("saturation split",by_sat,["prog","satbin","mapping"]),("bright AB bins",by_abbin,["prog","abbin","mapping"])]:
    lines.append(f"\n### {lab}")
    for _,r in df.sort_values(keys).iterrows(): lines.append(" ".join(f"{k}={r[k]}" for k in keys)+": "+fmt(r.to_dict()))
lines.append("\n### Controls by sample, all deep pooled")
for _,r in by_sample_all.sort_values(["sample","mapping"]).iterrows(): lines.append(f"{r['sample']} {r.mapping}: "+fmt(r.to_dict()))
lines.append(f"\n### Per-pair detections per program: {ndet} of {len(pairs)} pair-mapping groups (n>=20: {ntest}); all-deep pooled detections: {ndet_all}")
if ndet:
    for _,r in detpairs.iterrows(): lines.append(f"{r.prog} src wfi{int(r.src_det):02d} -> vic wfi{int(r.vic_det):02d} {r.mapping}: "+fmt(r.to_dict()))
else: lines.append("(none pass the frozen gate in any program; all per-program pair coefficients are bracketed limits)")
if ndet_all:
    lines.append("All-deep pooled detections:")
    for _,r in detall.iterrows(): lines.append(f"ALL src wfi{int(r.src_det):02d} -> vic wfi{int(r.vic_det):02d} {r.mapping}: "+fmt(r.to_dict()))
lines.append("\n### Per-program per-pair coefficient table (all groups: prog src vic mapping n coeff se gate)")
for _,r in pairs.sort_values(["prog","src_det","vic_det","mapping"]).iterrows():
    lines.append(f"{r.prog} wfi{int(r.src_det):02d} wfi{int(r.vic_det):02d} {r.mapping} n={int(r.n)} coeff={r.coeff:.3e} se={r.se_coeff:.1e} DOM={r.dom:.1f} gate={r.gate}")
lines.append(f"\n### Counts: rows={len(M)} targets={M.tid.nunique()} clean_bright_rows={summ['n_clean_bright']} pooled shifted med={shiftmed:.1f} nJy pooled vic med={vicmed:.1f} nJy")
open(W+"tables.txt","w").write("\n".join(lines)+"\n")
open(W+"pairs_table.txt","w").write("\n".join(lines)+"\n")
print("\n".join(lines[:80])); print(f"DONE fit detections_prog={ndet}/{len(pairs)} alldeep={ndet_all}")
