import os
for _k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_k]="1"
import sys, json, time, numpy as np, pandas as pd
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import rrlib as R
OUT=os.path.join(R.WORK,"results"); os.makedirs(OUT,exist_ok=True)
allZ=[]; rows=[]
t00=time.time()
for di in range(1,19):
    det=f"wfi{di:02d}"
    _,pool=R.load_pool(det,1)
    mt=np.load(os.path.join(R.S1,f"{det}_d1_meta.npz")); t=mt["t"]; good=mt["good"]; tg=t[good]
    Q,npar,_nu=R.get_Q(det,good,1)
    row=R.row_index(det,1)
    r=np.load(os.path.join(R.S1,f"{det}_d1_r.npy"),mmap_mode="r")
    idx=np.array([row[int(s)] for s in pool.sid.values])
    y=np.array(r[idx][:,good],"f4")
    gls=R.GLSLite(tg,Q,npar)
    rng=np.random.default_rng(9000+di)
    ysh=y.copy()
    # per-row permutation over good axis (nan-aware: permute values incl nan positions as lmcvar shuffle_rows on good cols)
    for i in range(len(ysh)):
        ysh[i]=rng.permutation(ysh[i])
    yshp=ysh@Q.T
    b=gls.best(ysh[p:=slice(None)] if False else yshp)
    allZ.append(b["Z"])
    rows.append(dict(det=det,n_pool=len(pool),scr_maxZ=float(np.max(b["Z"])),scr_nZ20=int((b["Z"]>=20).sum()),ret_at_1p2=float(gls.ret[np.argmin(np.abs(gls.f-1.2))]),ret_at_2=float(gls.ret[np.argmin(np.abs(gls.f-2.0))]),ret_at_4=float(gls.ret[np.argmin(np.abs(gls.f-4.0))])))
    print(det,len(pool),"scr_maxZ",round(float(np.max(b['Z'])),1),"elapsed",round(time.time()-t00,1),flush=True)
    pd.DataFrame(rows).to_csv(os.path.join(OUT,"01_by_detector.csv"),index=False)
Z=np.concatenate(allZ)
# frozen rule: smallest Z (on 0.5 grid from 5 to 200) with <=5 scrambled stars >=Z
Z0=None
for cand in np.arange(5,500.5,0.5):
    if int((Z>=cand).sum())<=5: Z0=float(cand); break
if Z0 is None: Z0=500.0
th=dict(Z0=Z0,n_pool=int(len(Z)),scr_pass_at_Z0=int((Z>=Z0).sum()),scr_max=float(Z.max()),scr_p999=float(np.quantile(Z,0.999)),rule="smallest Z on 0.5 grid with <=5 scrambled HB-pool stars >=Z; computed before real search (RULES sec.3)",date="2026-12-12")
json.dump(th,open(os.path.join(OUT,"thresholds.json"),"w"),indent=1)
print("THRESHOLDS",th)
print(pd.DataFrame(rows).to_string(index=False))
