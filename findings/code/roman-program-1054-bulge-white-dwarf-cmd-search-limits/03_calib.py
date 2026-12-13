import os
for _k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_k]="1"
import numpy as np, pandas as pd
OUT=os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),"work/muse_wdbulge/results")
def mag(f):
    with np.errstate(invalid="ignore",divide="ignore"): return 31.4-2.5*np.log10(np.where(f>0,f,np.nan))
def qstats(x):
    x=x[np.isfinite(x)]
    if len(x)<5: return f"n={len(x)} (too few)"
    return f"n={len(x)} median={np.median(x):.3f} q05={np.percentile(x,5):.3f} q25={np.percentile(x,25):.3f} q75={np.percentile(x,75):.3f} q95={np.percentile(x,95):.3f}"
L=[]
# P1
p=pd.read_parquet(f"{OUT}/matched_p1.parquet")
p["m106"]=mag(p.f106.values); p["m129"]=mag(p.f129.values); p["m158"]=mag(p.f158.values)
p["sn106"]=p.f106/p.e106; p["sn129"]=p.f129/p.e129; p["sn158"]=p.f158/p.e158
p["C1"]=p.m106-p.m158; p["C2"]=p.m129-p.m158
clean=p[(p.sn158>=10)&(p.sn106>=10)&(p.sn129>=8)&(~p.ext158)&np.isfinite(p.C1)&np.isfinite(p.C2)].copy()
L.append(f"P1 matched rows={len(p)} clean={len(clean)} flag158==0 frac={float((clean.img158==0).mean()):.3f} nn median={clean.nn158.median():.2f}as frac nn>=1as={float((clean.nn158>=1).mean()):.3f}")
br=clean[(clean.m158>=18)&(clean.m158<22)]
L.append(f"P1 bright locus (m158 18-22) C1 F106-F158: {qstats(br.C1.values)}")
L.append(f"P1 bright locus C2 F129-F158: {qstats(br.C2.values)}")
for lo,hi,lab in [(18,23,"A"),(23,25,"B"),(25,26.5,"C")]:
    L.append(f"P1 clean tier {lab} ({lo}-{hi}): {int(((clean.m158>=lo)&(clean.m158<hi)).sum())}")
L.append("P1 clean counts by 1mag:")
for lo in range(17,29):
    n=int(((clean.m158>=lo)&(clean.m158<lo+1)).sum())
    if n: L.append(f"  m158 {lo}-{lo+1}: {n}")
clean.to_parquet(f"{OUT}/clean_p1.parquet",index=False)
# P2
q=pd.read_parquet(f"{OUT}/matched_p2.parquet")
q["m062"]=mag(q.f062.values); q["m184"]=mag(q.f184.values)
q["sn062"]=q.f062/q.e062; q["sn184"]=q.f184/q.e184; q["C1"]=q.m062-q.m184
cl=q[(q.sn184>=10)&(q.sn062>=10)&(~q.ext184)&np.isfinite(q.C1)].copy()
L.append(f"P2 matched kept={len(q)} clean={len(cl)} flag184==0 frac={float((cl.img184==0).mean()) if len(cl) else 0:.3f} nn median={cl.nn184.median() if len(cl) else np.nan:.2f}as frac nn>=1={float((cl.nn184>=1).mean()) if len(cl) else 0:.3f}")
br=cl[(cl.m184>=18)&(cl.m184<22)]
L.append(f"P2 bright locus (m184 18-22) C1 F062-F184: {qstats(br.C1.values)}")
for lo,hi,lab in [(18,23,"A"),(23,25,"B"),(25,26.5,"C")]:
    L.append(f"P2 clean tier {lab} ({lo}-{hi}): {int(((cl.m184>=lo)&(cl.m184<hi)).sum())}")
L.append("P2 clean counts by 1mag:")
for lo in range(17,29):
    n=int(((cl.m184>=lo)&(cl.m184<lo+1)).sum())
    if n: L.append(f"  m184 {lo}-{lo+1}: {n}")
# per-pointing locus gauge (bright clean median C1 per detector pointing)
g=br.groupby(["exp184","det"]).agg(n=("C1","size"),med=("C1","median"),q25=("C1",lambda s: np.percentile(s,25))).reset_index()
g.to_csv(f"{OUT}/p2_pointing_locus.csv",index=False)
if len(g):
    L.append(f"P2 pointing locus: {len(g)} pointings with >=1 bright clean; median-of-medians={g.med.median():.3f} q10={np.percentile(g.med,10):.3f} q90={np.percentile(g.med,90):.3f} min={g.med.min():.3f} max={g.med.max():.3f}")
    L.append("P2 15 bluest pointings (exp,det,n,medC1):")
    for _,r in g.nsmallest(15,"med").iterrows(): L.append(f"  {r.exp184} {r.det} n={int(r.n)} med={r.med:.3f}")
    L.append("P2 15 reddest pointings:")
    for _,r in g.nlargest(15,"med").iterrows(): L.append(f"  {r.exp184} {r.det} n={int(r.n)} med={r.med:.3f}")
cl.to_parquet(f"{OUT}/clean_p2.parquet",index=False)
txt="\n".join(L); open(f"{OUT}/calib.txt","w").write(txt+"\n"); print(txt); print("DONE03")
