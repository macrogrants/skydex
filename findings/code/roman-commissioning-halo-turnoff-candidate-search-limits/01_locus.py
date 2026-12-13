import os
for _k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_k]="1"
import numpy as np, pandas as pd, pyarrow.parquet as pq, json

EE={"f062":0.80,"f087":0.79,"f106":0.78,"f129":0.71,"f158":0.62,"f184":0.52}
def mag(f,ee):
    f=np.asarray(f,float)*ee
    out=np.full(len(f),np.nan); ok=np.isfinite(f)&(f>0); out[ok]=31.4-2.5*np.log10(f[ok]); return out

# theory blackbody AB colours at pivots (Planck f_nu)
piv={"f062":0.62,"f087":0.87,"f106":1.06,"f129":1.29,"f158":1.58,"f184":1.84}
h,c,k=6.626e-34,2.998e8,1.381e-23
def bb(T):
    m={}
    for f,um in piv.items():
        lam=um*1e-6; nu=c/lam; x=h*nu/(k*T)
        m[f]=nu**3/(np.exp(x)-1) if x<700 else 0.0
    return {f:31.4-2.5*np.log10(v) if v>0 else np.nan for f,v in m.items()}
print("THEORY blackbody colours (mag_a-mag_158)")
theory={}
for T in (4000,5000,6000,7000,8000,10000,12000,20000):
    mm=bb(T); theory[T]={f:mm[f]-mm["f158"] for f in piv}
    print(T, {f:round(theory[T][f],3) for f in ("f062","f087","f106","f129","f184")})

rows=[]
def load(prog,filters):
    cols=["ra","dec","cell","nn_arcsec","brightdist_arcsec"]
    for f in filters: cols+=[f"f_{f}",f"e_{f}",f"ext_{f}",f"r50_{f}",f"fwhm_{f}",f"ndates_{f}"]
    d=pq.read_table(f"work/muse_bluecompact/sample_{prog}.parquet",columns=cols).to_pandas()
    for f in filters:
        d[f"m_{f}"]=mag(d[f"f_{f}"].values,EE[f]); d[f"sn_{f}"]=d[f"f_{f}"].values/d[f"e_{f}"].values
    return d

calib=json.load(open("work/muse_bluecompact/calib.json"))
for prog,filters in [(1062,["f062","f087","f106","f129","f158","f184"]),(1084,["f087","f106","f129","f158","f184"]),(1049,["f062","f158"])]:
    d=load(prog,filters)
    print(f"\n=== {prog} rows={len(d)} filters={filters} stellar_r50_f158={calib[str(prog)]['f158']['r50']:.4f} fwhm={calib[str(prog)]['f158']['fwhm']:.4f}")
    # bright point locus: m158 18-22, ext<0.5, sn>=20 in all filters present, r50 ratio 0.5-1.6
    m=(d.m_f158>=18)&(d.m_f158<22)&(d.ext_f158<0.5)
    for f in filters: m&= (d[f"sn_{f}"]>=20)&np.isfinite(d[f"m_{f}"])
    rs=calib[str(prog)]["f158"]["r50"]; m&= (d.r50_f158>=0.5*rs)&(d.r50_f158<=1.6*rs)
    s=d[m]
    print(f"bright point locus n={len(s)}")
    outs={"prog":prog,"n18_22":len(s)}
    for f in filters:
        if f=="f158": continue
        col=s[f"m_{f}"]-s.m_f158
        q=np.quantile(col,[0.01,0.05,0.10,0.25,0.50,0.75,0.95])
        print(f"  {f}-f158 q01/05/10/25/50/75/95 = "+" ".join(f"{v:.3f}" for v in q))
        outs[f"q_{f}"]=[float(v) for v in q]
    for lo,hi in [(18,20),(20,22),(22,23.5)]:
        mm=(d.m_f158>=lo)&(d.m_f158<hi)&(d.ext_f158<0.5)
        for f in filters: mm&=(d[f"sn_{f}"]>=15)&np.isfinite(d[f"m_{f}"])
        mm&=(d.r50_f158>=0.5*rs)&(d.r50_f158<=1.6*rs)
        ss=d[mm]
        print(f"  magbin {lo}-{hi} n={len(ss)}", end="")
        for f in filters:
            if f=="f158": continue
            col=ss[f"m_{f}"]-ss.m_f158
            print(f" {f}:med{np.median(col):.2f}/q05{np.quantile(col,0.05):.2f}/q01{np.quantile(col,0.01):.2f}",end="")
        print()
    rows.append(outs)
json.dump({"theory":theory,"locus":rows},open("work/muse_metalpoorstars/locus.json","w"),indent=1)
print("wrote work/muse_metalpoorstars/locus.json")
