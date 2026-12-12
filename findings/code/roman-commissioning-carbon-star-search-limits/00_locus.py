"""Stage-0 locus (disclosed in RULES before selection): bright point-like stacked
sources per field from read-only redcompact samples. No candidate colour cut applied.
Outputs locus_percentiles.csv, locus_bright_sample_counts, colour distributions binned."""
import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import numpy as np, pandas as pd
EE=dict(f062=0.80,f087=0.79,f106=0.78,f129=0.71,f158=0.62,f184=0.52)
def mag(f,e,filt):
    fc=f.astype("f8")/EE[filt]; ec=e.astype("f8")/EE[filt]
    m=31.4-2.5*np.log10(np.where(fc>0,fc,np.nan))
    me=np.where((fc>0)&(ec>0),2.5/np.log(10)*ec/np.where(fc>0,fc,np.nan),np.nan)
    return m,me
rows=[]; binrows=[]
for prog in ["1049","1062","1084"]:
    D=pd.read_parquet(f"work/muse_redcompact/sample_{prog}.parquet")
    C={}
    for f in EE:
        if f"f_{f}" in D:
            m,me=mag(D[f"f_{f}"].to_numpy("f8"),D[f"e_{f}"].to_numpy("f8"),f)
            C[f"m_{f}"]=m; C[f"me_{f}"]=me; C[f"sn_{f}"]=D[f"f_{f}"].to_numpy("f8")/np.where(D[f"e_{f}"].to_numpy("f8")>0,D[f"e_{f}"].to_numpy("f8"),np.nan)
    # bright point-like definition for locus ONLY (same R2-ish, no colour)
    pt = (C.get("sn_f158",np.zeros(len(D)))>=30) & (D.sharp_f158.to_numpy("f8")>=0.30)&(D.sharp_f158.to_numpy("f8")<=1.30)&(D.ext_f158.to_numpy("f8")<0.5)
    # mag range for locus bright stars (avoid saturated very bright, include well measured)
    pt &= (C["m_f158"]>=18.0)&(C["m_f158"]<=23.0)
    print(prog,"locus bright pointlike",int(pt.sum()),"of",len(D),flush=True)
    pairs=[("f062","f158"),("f087","f158"),("f106","f158"),("f129","f158"),("f158","f184"),("f129","f184"),("f106","f184"),("f062","f184"),("f087","f106")]
    for a,b in pairs:
        if f"m_{a}" not in C or f"m_{b}" not in C: continue
        sel=pt & (C.get(f"sn_{a}",np.zeros(len(D)))>=10)&(C[f"sn_f158"]>=30)&np.isfinite(C[f"m_{a}"])&np.isfinite(C[f"m_{b}"])
        if b!="f158": sel &= C.get(f"sn_{b}",np.zeros(len(D)))>=10
        c=C[f"m_{a}"][sel]-C[f"m_{b}"][sel]
        if len(c)<20: continue
        q=np.nanpercentile(c,[0.1,1,5,25,50,75,95,99,99.5,99.9,99.99])
        rows.append(dict(prog=prog,pair=f"{a}-{b}",n=int(len(c)),min=float(np.nanmin(c)),p01=q[0],p1=q[1],p5=q[2],p25=q[3],median=q[4],p75=q[5],p95=q[6],p99=q[7],p995=q[8],p999=q[9],p9999=q[10],max=float(np.nanmax(c))))
    # magnitude-binned medians / reddest tails for main colours
    for a,b in [("f062","f158"),("f106","f158"),("f129","f158"),("f158","f184")]:
        if f"m_{a}" not in C: continue
        sel=pt & (C.get(f"sn_{a}",np.zeros(len(D)))>=5)&np.isfinite(C[f"m_{a}"])
        mm=C["m_f158"][sel]; cc=C[f"m_{a}"][sel]-C["m_f158"][sel]
        for lo in range(18,24):
            s=(mm>=lo)&(mm<lo+1)
            if s.sum()<20: continue
            binrows.append(dict(prog=prog,pair=f"{a}-f158",maglo=lo,n=int(s.sum()),median=float(np.median(cc[s])),p95=float(np.percentile(cc[s],95)),p99=float(np.percentile(cc[s],99)),p999=float(np.percentile(cc[s],99.9)),max=float(np.max(cc[s]))))
pd.DataFrame(rows).to_csv("work/muse_carbonstars/locus_percentiles.csv",index=False)
pd.DataFrame(binrows).to_csv("work/muse_carbonstars/locus_by_mag.csv",index=False)
print(pd.DataFrame(rows).to_string())
print(pd.DataFrame(binrows).to_string())
