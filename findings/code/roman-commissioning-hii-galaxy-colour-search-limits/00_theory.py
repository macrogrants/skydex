import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import numpy as np, pandas as pd
# Top-hat Roman filters (approx edges um, pivot um)
FILT={"f062":(0.575,0.710,0.62),"f087":(0.759,0.977,0.87),"f106":(0.928,1.190,1.06),"f129":(1.160,1.420,1.29),"f158":(1.380,1.770,1.58),"f184":(1.630,2.050,1.84)}
W=np.linspace(0.30,3.0,27001)  # rest um for continuum shape; spectrum computed rest then shifted via interp on obs grid
WOBS=np.linspace(0.30,3.0,27001)
LINES=[(0.3727,30),(0.4861,100),(0.4959,120),(0.5007,360),(0.5876,25),(0.6300,25),(0.6548,40),(0.6563,420),(0.6583,120),(0.6717,35),(0.6731,35),(0.9069,80),(0.9531,240),(1.0830,60),(1.2818,35),(1.8751,120)]
def spectrum(beta,z,with_lines=True):
    lam=WOBS/(1+z)
    cont=lam**beta
    # f_lambda rest-shape evaluated at rest lam; lines in rest frame: add gaussians on obs grid centred lam*(1+z)
    spec=cont.copy()
    if with_lines:
        for lam0,ew in LINES:
            lo=lam0*(1+z); cont_at=lam0**beta
            amp=(ew/10000.0)*cont_at/(np.sqrt(2*np.pi)*0.0008)  # um units: EW um = ew/1e4, sigma obs approx ignore (1+z) div
            spec+=amp*np.exp(-0.5*((WOBS-lo)/0.0008)**2)*(1+z)
    return spec
def mags(beta,z,lines=True):
    s=spectrum(beta,z,lines); out={}
    for k,(a,b,piv) in FILT.items():
        m=(WOBS>=a)&(WOBS<=b)
        # mean f_nu approx: f_lambda * lam^2/c ; band avg weighted flat in f_lambda top-hat
        fnu=np.trapezoid(s[m]*WOBS[m]**2,WOBS[m])/(b-a)
        out[k]=-2.5*np.log10(fnu)
    return out
def excess(m):
    ks=list(FILT.keys()); piv=np.array([FILT[k][2] for k in ks]); mm=np.array([m[k] for k in ks])
    ex={}
    for i in range(1,len(ks)-1):
        # interp in log lambda between neighbours
        w=(np.log(piv[i])-np.log(piv[i-1]))/(np.log(piv[i+1])-np.log(piv[i-1])); interp=mm[i-1]*(1-w)+mm[i+1]*w
        ex[ks[i]]=interp-mm[i]
    return ex
rows=[]
for beta in (-2.5,-2.0,-1.5):
  for z in [0.0,0.1,0.2,0.3,0.45,0.6,0.8,1.0,1.2,1.4,1.6,1.8,2.0]:
    m=mags(beta,z,True); mc=mags(beta,z,False); ex=excess(m); exc=excess(mc)
    r=dict(beta=beta,z=z)
    for k in FILT: r[f"m{k}"] = m[k]-m["f158"]; r[f"boost_{k}"]=mc[k]-m[k]
    for k,v in ex.items(): r[f"ex_{k}"]=v; r[f"excont_{k}"]=exc[k]
    rows.append(r)
D=pd.DataFrame(rows); D.to_csv("work/muse_hiigal/theory_colours.csv",index=False)
pd.set_option("display.width",250)
print(D[["beta","z","mf062","mf087","mf106","mf129","mf158","mf184","ex_f087","ex_f106","ex_f129","ex_f158"]].round(3).to_string(index=False))
print("\nBoost (cont-line mag, >0.25 flagged in text):")
print(D[["beta","z","boost_f062","boost_f087","boost_f106","boost_f129","boost_f158","boost_f184"]].round(3).to_string(index=False))
