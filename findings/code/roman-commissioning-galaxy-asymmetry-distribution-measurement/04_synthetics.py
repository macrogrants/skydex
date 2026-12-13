"""Synthetic symmetric (null) and asymmetric (recovery) stamps through measure_A.
Design frozen in RULES.md. usage: 04_synthetics.py"""
import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import sys; sys.path.insert(0,"code/muse_galasym")
import numpy as np, pandas as pd
from asym import measure_A
PX=0.055; N=181
M=pd.read_csv("work/muse_galasym/measure.csv",dtype={"prog":str})
ok=M[(M.status=="OK")&np.isfinite(M.bg_sigma)]
sigma_med=float(np.median(ok.bg_sigma)); print("sigma_med from real stamps (nJy/px) =",sigma_med, "n=",len(ok))
yy,xx=np.mgrid[0:N,0:N]
def model(flux_total,r50_as,e,pa_deg,cx=90.4,cy=89.6):
    pa=np.radians(pa_deg); dx=xx-cx; dy=yy-cy
    u=dx*np.cos(pa)+dy*np.sin(pa); v=-dx*np.sin(pa)+dy*np.cos(pa)
    smaj=(r50_as/PX)/1.1774; smin=smaj*(1-e)
    g=np.exp(-0.5*((u/smaj)**2+(v/smin)**2))
    return g*(flux_total/g.sum())
def make(kind,mag,r50_as,e,pa,ratio,sep_as,comp_pa,rng):
    F=10**((31.4-mag)/2.5)
    primary=model(F/(1+ratio) if ratio>0 else F, r50_as,e,pa)
    # note: total = F in all cases: primary scaled down when companion added
    st=primary.copy()
    if ratio>0:
        sep_px=sep_as/PX; ox=sep_px*np.cos(np.radians(comp_pa)); oy=sep_px*np.sin(np.radians(comp_pa))
        st=st+model(F*ratio/(1+ratio), r50_as*0.6, e, pa, cx=90.4+ox, cy=89.6+oy)
    st=st+rng.normal(0,sigma_med,st.shape)
    return st
rows=[]; rng=np.random.default_rng(20261216)
r50s=[0.25,0.40,0.60]; es=[0.0,0.3,0.5]; pas=[0,45,90]; comp_pas=[0,90,180,270]
seq=0
for mag in (20.5,22.0):
    for j in range(30):
        seq+=1; r50_as=r50s[j%3]; e=es[j%3]; pa=pas[j%3]
        st=make("sym",mag,r50_as,e,pa,0.0,0,0,rng); mm=measure_A(st,r50_as)
        rows.append(dict(syn_id=f"SYN{seq:03d}",kind="sym",mag_level=mag,r50in=r50_as,ellip=e,pa=pa,ratio=0.0,**mm))
    for ratio in (0.30,0.60):
        for j in range(30):
            seq+=1; r50_as=r50s[j%3]; e=es[j%3]; pa=pas[j%3]; cpa=comp_pas[j%4]
            st=make("asym",mag,r50_as,e,pa,ratio,0.9,cpa,rng); mm=measure_A(st,r50_as)
            rows.append(dict(syn_id=f"SYN{seq:03d}",kind=f"asym{ratio:.2f}",mag_level=mag,r50in=r50_as,ellip=e,pa=pa,ratio=ratio,comp_pa=cpa,**mm))
D=pd.DataFrame(rows); D.to_csv("work/muse_galasym/synthetics.csv",index=False)
TH=[0.35,0.50,0.75,1.0]; lines=[f"sigma_med={sigma_med:.3f} nJy/px from {len(ok)} real stamps; total synthetic n={len(D)}"]
for (kind,mag),sub in D.groupby(["kind","mag_level"]):
    fr=" ".join(f"A>={t}:{int((sub.A>=t).sum())}/{len(sub)}" for t in TH)
    lines.append(f"{kind} m={mag} n={len(sub)} A median {sub.A.median():.3f} p90 {sub.A.quantile(0.9):.3f}  {fr}")
for kind,sub in D.groupby("kind"):
    fr=" ".join(f"A>={t}:{int((sub.A>=t).sum())}/{len(sub)} = {100*float((sub.A>=t).mean()):.1f}%" for t in TH)
    lines.append(f"ALL {kind}: {fr}")
open("work/muse_galasym/synthetics_summary.txt","w").write("\n".join(lines)+"\n")
print("\n".join(lines))
