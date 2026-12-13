import os
for _k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_k]="1"
import numpy as np, pandas as pd
ROOT="."; OUT=f"{ROOT}/work/muse_bddvar/results"; os.makedirs(OUT,exist_ok=True)
log=[]
def say(s): print(s,flush=True); log.append(str(s))
s=pd.read_csv(f"{ROOT}/work/muse_deepvar/results/sample.csv")
cov=pd.read_csv(f"{ROOT}/work/muse_deepvar/results/lc_coverage.csv")
def mag(f): return 31.4-2.5*np.log10(np.where(f>0,f,np.nan))
for f in ["f087","f106","f129","f158","f184"]: s["m_"+f]=mag(s["f_"+f].values)
s["c087_184"]=s.m_f087-s.m_f184; s["c087_106"]=s.m_f087-s.m_f106
s["c106_129"]=s.m_f106-s.m_f129; s["c129_158"]=s.m_f129-s.m_f158; s["c158_184"]=s.m_f158-s.m_f184
adj=np.abs(np.diff(s[["m_f087","m_f106","m_f129","m_f158","m_f184"]].values,axis=1))
s["max_adj_jump"]=np.nanmax(adj,axis=1)
s=s.merge(cov[["rid","n","ndate","n_filt","med_sn","searchable"]],on="rid",how="left")
finite_pos=np.all([s["f_"+f].values>0 for f in ["f087","f106","f129","f158","f184"]],axis=0) & np.isfinite(s[["m_f087","m_f106","m_f129","m_f158","m_f184"]].values).all(axis=1)
a=s.c087_184.values>=1.50; b=s.c087_106.values>=0.80; c=s.max_adj_jump.values<2.0; e=s.searchable.values==True
say(f"deepvar sample N={len(s)} searchable={int(e.sum())}")
say(f"clause (a) F087-F184>=1.50: {int(a.sum())}")
say(f"(a)+(b) F087-F106>=0.80: {int((a&b).sum())}")
say(f"(a)+(b)+(d) finite>0 all fluxes: {int((a&b&finite_pos).sum())}")
say(f"(a)+(b)+(d)+(e) searchable: {int((a&b&finite_pos&e).sum())}")
say(f"primary BD box (a)+(b)+(c) jump<2+(d)+(e): {int((a&b&c&finite_pos&e).sum())}")
bd=s[a&b&c&finite_pos&e].copy()
adjac=s[a&b&finite_pos&e&~c].copy()
say(f"box-adjacent artefact (fails c only): {len(adjac)} rids={adjac.rid.tolist()}")
ctl=s[(s.c087_184>=1.00)&(s.c087_184<1.50)&(s.c087_106>=0.60)&e].copy()
say(f"control red shoulder 1.00<=F087-F184<1.50 & F087-F106>=0.60 & searchable: {len(ctl)}")
cols=["rid","ra","dec","m_f087","m_f106","m_f129","m_f158","m_f184","c087_184","c087_106","c106_129","c129_158","c158_184","max_adj_jump","ext_f158","nn","edge_min","n","ndate","n_filt","med_sn","nrow_f087","nrow_f106","nrow_f129","nrow_f158","nrow_f184"]
bd.sort_values("c087_184",ascending=False)[cols].to_csv(f"{OUT}/bd_candidates.csv",index=False)
ctl.sort_values("c087_184",ascending=False)[cols].to_csv(f"{OUT}/controls.csv",index=False)
adjac[cols].to_csv(f"{OUT}/box_adjacent.csv",index=False)
say("BD candidates:\n"+bd.sort_values("c087_184",ascending=False)[cols].to_string(index=False))
say(f"BD coverage: n median {bd.n.median():.0f} range {bd.n.min()}-{bd.n.max()}; ndate median {bd.ndate.median():.0f} range {bd.ndate.min()}-{bd.ndate.max()}; m158 median {bd.m_f158.median():.2f}")
say(f"control coverage: n median {ctl.n.median():.0f}; m158 median {ctl.m_f158.median():.2f} (BD {bd.m_f158.median():.2f})")
open(f"{OUT}/selection_log.txt","w").write("\n".join(log))
print("DONE")
