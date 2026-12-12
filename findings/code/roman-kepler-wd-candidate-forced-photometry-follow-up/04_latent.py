"""Latent-predecessor check (RULES sec.5) for every forced-passing group."""
import os
for _k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_k]="1"
import sys
sys.path.insert(0,"code")
import numpy as np, pandas as pd, s3util
OUT="work/muse_wdforced/results"; SCR="work/muse_wdforced/scratch_lat"; os.makedirs(SCR,exist_ok=True)
m=pd.read_csv(f"{OUT}/forced_measurements.csv"); m=m[m.status=="ok"].copy()
gr=pd.read_csv(f"{OUT}/forced_groups.csv")
passing=gr[gr.forced_pass.astype(str).isin(["True","true","TRUE"]) | (gr.forced_pass==True)]
print(f"passing groups={len(passing)}")
foot=pd.read_csv("work/pm/kepler1087/footprint_det.csv")
etab=foot.groupby("exp").agg(mjd=("mjd","first")).reset_index().sort_values("mjd").reset_index(drop=True)
etab["k"]=np.arange(len(etab)); k_of={str(e):int(k) for e,k in zip(etab.exp,etab.k)}
def prog_of(exp): return str(int(str(exp)[1:6]))
rows=[]
for _,grow in passing.iterrows():
    tid=str(grow.target_id); visit=int(grow.visit)
    g=m[(m.target_id==tid)&(m.visit==visit)].sort_values("mjd")
    med=float(np.median(g.flux_r4.values))
    for _,r in g.iterrows():
        exp=str(r.exp); det=int(r.det); x=float(r.x); y=float(r.y); dev=float(r.flux_r4-med)
        est=0.0; k=k_of.get(exp,None)
        for back in (1,2):
            if k is None or k-back<0: continue
            pexp=str(etab.exp.iloc[k-back])
            base=pexp.rsplit("_",1)[0] if pexp.rsplit("_",1)[-1] in ("f146",) else pexp
            fkey=f"roman/public/{prog_of(pexp)}/L4/{base}_wfi{det:02d}_f146_cat.parquet"
            dest=f"{SCR}/lat_cat.parquet"; rec=dict(target_id=tid,role=str(r.role),visit=visit,exp=exp,det=det,back=back,prev_exp=pexp,
                        n6=np.nan,bright_flux_6px=np.nan,status="ok",dev_flux=dev)
            try:
                s3util.get(fkey,dest); c=pd.read_parquet(dest)
                d=np.hypot(c.x_psf.values-x,c.y_psf.values-y); fl=c.psf_flux.values
                m6=(d<6)&np.isfinite(fl); rec["n6"]=int(m6.sum())
                if m6.any(): rec["bright_flux_6px"]=float(np.max(fl[m6]))
            except Exception as e:
                rec["status"]=f"FAILED {type(e).__name__}: {e}"
            finally:
                if os.path.exists(dest): os.remove(dest)
            bf=rec["bright_flux_6px"]
            if np.isfinite(bf): est+=(1.2e-4*bf)*(1.0 if back==1 else 0.19)
            rec["est_latent_total_so_far"]=est
            rec["latent_frac_of_dev"]=est/abs(dev) if dev!=0 and np.isfinite(dev) else np.nan
            rows.append(rec); print(rec,flush=True)
pd.DataFrame(rows).to_csv(f"{OUT}/latent.csv",index=False)
print("DONE04")
