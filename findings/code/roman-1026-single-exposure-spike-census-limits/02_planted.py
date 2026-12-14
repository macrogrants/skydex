import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
# Planted separation test (RULES sec.3), binding gate. Same measure/verdict as real stamps.
import sys, json
import numpy as np, pandas as pd
sys.path.insert(0,"code/muse_1026flare")
from pixlib import measure_stamp, verdict
rng=np.random.default_rng(20261213)
N=200; H=41; C=20.0
# noise sigma: fixed constant representative of annulus MAD in nJy/px for this exposure depth
# (order of the L2 background scatter); flux grid spans capped-sample totals.
NOISE=60.0
fluxes=10**rng.uniform(np.log10(5e4),np.log10(3e5),N)  # A1: capped-sample bright range
rows=[]
yy,xx=np.mgrid[0:H,0:H]
for i in range(N):
    dx,dy=rng.uniform(-0.5,0.5,2)
    # A1: Moffat beta=2.5, FWHM 1.7 px -> alpha = FWHM/(2*sqrt(2^(1/beta)-1)) = 1.50 px
    alpha=1.50; beta=2.5
    stamp=(1.0+(((xx-(C+dx))**2+(yy-(C+dy))**2)/alpha**2))**(-beta)
    stamp*=fluxes[i]/stamp.sum()
    stamp=stamp+rng.normal(0,NOISE,(H,H))
    m=measure_stamp(stamp,C+dx,C+dy); m.update(cls="PSF",i=i,verdict=verdict(m)); rows.append(m)
for i in range(N):
    stamp=np.zeros((H,H)); kind=i%3
    if kind==0:
        stamp[20,20]=fluxes[i]
    elif kind==1:
        stamp[20,20]=fluxes[i]*0.6; stamp[21,21]=fluxes[i]*0.4
    else:
        stamp[20,19:22]=fluxes[i]/3
    stamp=stamp+rng.normal(0,NOISE,(H,H))
    m=measure_stamp(stamp,20.0,20.0); m.update(cls="CR",i=i,kind=int(kind),verdict=verdict(m)); rows.append(m)
D=pd.DataFrame(rows)
D.to_csv("work/muse_1026flare/results/planted.csv",index=False)
summ={}
for cls,g in D.groupby("cls"):
    summ[cls]={k:int(v) for k,v in g.verdict.value_counts().items()}
    summ[cls]["n"]=int(len(g)); summ[cls]["pass_rate"]=float((g.verdict=="PASS_PSF").mean())
gate=bool(summ["PSF"]["pass_rate"]>=0.80 and summ["CR"]["pass_rate"]<=0.20)
info=dict(noise_njy_px=NOISE,flux_range_njy=[float(fluxes.min()),float(fluxes.max())],results=summ,
          median_r15_5={c:float(g.r15_5.median()) for c,g in D.groupby("cls")},
          median_peakfrac={c:float(g.peakfrac.median()) for c,g in D.groupby("cls")},
          median_sigma_mom={c:float(g.sigma_mom.median()) for c,g in D.groupby("cls")},
          SEPARATION_GATE_PASS=gate)
json.dump(info,open("work/muse_1026flare/results/planted.json","w"),indent=1)
print(json.dumps(info,indent=1),flush=True)
print("02 DONE gate_pass=",gate,flush=True)
