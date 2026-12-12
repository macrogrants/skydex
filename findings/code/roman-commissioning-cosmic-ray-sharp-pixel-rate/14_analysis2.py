import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[v]="1"
import glob, numpy as np, pandas as pd
from scipy import stats
df=pd.read_csv("work/muse_cosmicrate/per_detexp.csv")
out=[]
def pr(s=""): out.append(str(s)); print(s)
for prog,g in df.groupby("prog"):
    N=int(g.n_real_clean.sum()); I=int(g.n_inv_clean.sum()); J=int(g.jump_any.sum())
    pr(f"prog{prog} N={N} Inv={I} net={N-I} jump_any={J} jump_frac_of_real={J/N:.3f} jump_frac_of_net={J/max(N-I,1):.3f} dnu_peak_frac={g.dnu_peak.sum()/N:.3f}")
    # sig bins totals parse
    sb=np.zeros(4,int); ib=np.zeros(4,int)
    for s,t in zip(g.sig_bins,g.inv_sig_bins):
        sb+=np.array([int(x) for x in str(s).split(";")]); ib+=np.array([int(x) for x in str(t).split(";")])
    pr(f" sig bins real {sb.tolist()} inv {ib.tolist()} net {(sb-ib).tolist()}")
    for lohi,n,i in [("12-20",sb[0],ib[0]),("20-40",sb[1],ib[1]),("40-100",sb[2],ib[2]),(">100",sb[3],ib[3])]:
        pr(f"  sig{lohi}: real={n} inv={i} net={n-i}")
pr("")
# paired time variation: deep same det Oct14 vs Oct29 (exp groups), highcad cycle1 (highA) vs cycle2 (highB) same det
for prog in ["1084","1049"]:
    g=df[df.prog==int(prog)].copy()
    # order by exp appearance: deep: _0001/_0002 on Oct14 are different det sets! pairing by det: each det has 1 exp on Oct14 and 1 on Oct29
    g["dategrp"]=np.where(g.exp.str.contains("2001001_0001|2001001_0002"),"A","B") if prog=="1049" else np.where(g.exp.str.contains("08002"),"Oct14","Oct29")
    if prog=="1049": g["dategrp"]=np.where(g.file.str.startswith("highA"),"cycle1","cycle2")
    piv=g.pivot_table(index="det",columns="dategrp",values="n_real_clean",aggfunc="sum")
    pr(f"{prog} paired per-det clean counts:\n{piv.to_string()}")
    a=piv.iloc[:,0].values.astype(float); b=piv.iloc[:,1].values.astype(float)
    # conditional binomial test on totals (same area approx per det pair; areas equal within det across pair? exptime same, area same det)
    pr(f" totals {a.sum():.0f} vs {b.sum():.0f} binom p={stats.binomtest(int(a.sum()),int(a.sum()+b.sum()),0.5).pvalue:.3f}")
    pivI=g.pivot_table(index="det",columns="dategrp",values="n_inv_clean",aggfunc="sum")
    pr(f" inv totals {pivI.iloc[:,0].sum()} vs {pivI.iloc[:,1].sum()}")
pr("")
# per detector per program table
rows=[]
for (prog,d),g in df.groupby(["prog","det"]):
    N=int(g.n_real_clean.sum()); I=int(g.n_inv_clean.sum()); A=float((g.area_pix*g.exptime).sum())
    rows.append(dict(prog=prog,det=int(d),ndetexp=len(g),N=N,Inv=I,net=N-I,rate_net_per1e6=(N-I)/A*1e6,rate_err=np.sqrt(N+I)/A*1e6,jump=N and int(g.jump_any.sum()),jump_frac=(int(g.jump_any.sum())/N if N else 0)))
t=pd.DataFrame(rows); t.to_csv("work/muse_cosmicrate/per_detector_program.csv",index=False); pr(t.to_string())
open("work/muse_cosmicrate/summary2.txt","w").write("\n".join(out))
# quadrant check for kept clusters per det (pooled programs), from chunks: need union masks - approximate with raw r positions not in hw/dnu/persistent: reuse simple: skip (reported per-det only)
