import os
for _k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_k]="1"
import numpy as np, pandas as pd
OUT=os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),"work/muse_wdbulge/results")
th=pd.read_csv(f"{OUT}/theory_colours.csv").set_index("T")
def tcol(T,col): return float(th.loc[T,col])
rng=np.random.default_rng(20261213)
def scatter(tag,cf,col):
    d=pd.read_parquet(f"{OUT}/{cf}",columns=[col])
    v=d[col].values; v=v[np.isfinite(v)]
    return float((np.percentile(v,75)-np.percentile(v,25))/1.349), len(v)
s1,n1=scatter("P1","clean_p1.parquet","C1"); s2,n2=scatter("P2","clean_p2.parquet","C1")
print(f"observed clean C1 scatter (IQR/1.349, crude): P1 sigma={s1:.3f} (n={n1}) P2 sigma={s2:.3f} (n={n2})",flush=True)
# injection sigma: use photometric-scale scatter 0.15 mag floor, and observed IQR scatter as pessimistic case
rows=[]
for sub,col,lo,hi,kred,sig_obs in [("P1","F106-F158",-1.5,0.10,0.21,s1),("P2","F062-F184",-2.6,0.20,0.69,s2)]:
    for T in [5000,6000,8000,10000,15000]:
        c0=tcol(T,col)
        for AV in [0,0.5,1,2,4,8,16,25]:
            mu=c0+kred*AV
            for lab,sig in [("phot0.15",0.15),("obsIQR",sig_obs)]:
                draw=rng.normal(mu,sig,20000)
                rec=float(((draw>=lo)&(draw<=hi)).mean())
                rows.append(dict(sub=sub,T=T,AV=AV,sigma_lab=lab,sigma=sig,mu=mu,recovery=rec))
df=pd.DataFrame(rows); df.to_csv(f"{OUT}/injections.csv",index=False)
L=[f"P1 obs IQR sigma={s1:.3f} P2 obs IQR sigma={s2:.3f} (locus+reddening spread dominated; recovery with these sigmas is the pessimistic bound)"]
for sub in ["P1","P2"]:
    for lab in ["phot0.15","obsIQR"]:
        d=df[(df["sub"]==sub)&(df["sigma_lab"]==lab)]
        piv=d.pivot(index="T",columns="AV",values="recovery")
        L.append(f"== {sub} sigma={lab} recovery (rows Teff, cols A_V) ==")
        L.append(piv.round(3).to_string())
txt="\n".join(L); open(f"{OUT}/injections.txt","w").write(txt+"\n"); print(txt); print("DONE07")
