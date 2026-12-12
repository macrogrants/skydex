import os
os.environ["OMP_NUM_THREADS"]="1"; os.environ["OPENBLAS_NUM_THREADS"]="1"; os.environ["MKL_NUM_THREADS"]="1"; os.environ["NUMEXPR_NUM_THREADS"]="1"
import numpy as np, csv
piv={"f062":0.62,"f087":0.87,"f106":1.06,"f129":1.29,"f158":1.58,"f184":1.84}
def col(mag,a,b): return mag[a]-mag[b]
def mags_from_fnu(f):
    return {k:-2.5*np.log10(v) for k,v in f.items()}
rows=[]
# power laws f_nu ~ nu^alpha ; nu ~ 1/lambda
for alpha in [-1.0,-0.8,-0.5,-0.2,0.0]:
    f={k:(1.0/v)**alpha for k,v in piv.items()}
    m=mags_from_fnu(f)
    rows.append([f"powerlaw alpha={alpha}"]+[round(col(m,a,b),3) for a,b in [("f062","f158"),("f087","f158"),("f106","f158"),("f129","f158"),("f158","f184")]])
# reddened power law alpha=-0.5, A_lambda=Av*(0.55/lambda)^1.7
for Av in [0.5,1.0,2.0]:
    f={}
    for k,v in piv.items():
        A=Av*(0.55/v)**1.7
        f[k]=(1.0/v)**-0.5 * 10**(-0.4*A)
    m=mags_from_fnu(f)
    rows.append([f"powerlaw a=-0.5 Av={Av}"]+[round(col(m,a,b),3) for a,b in [("f062","f158"),("f087","f158"),("f106","f158"),("f129","f158"),("f158","f184")]])
# blackbodies Planck f_nu
h=6.626e-34; c=2.998e8; kb=1.381e-23
for T in [3000,4000,5000,6000,8000,10000,20000]:
    f={}
    for k,v in piv.items():
        lam=v*1e-6; nu=c/lam; x=h*nu/(kb*T)
        f[k]=(nu**3)/(np.exp(x)-1.0)
    m=mags_from_fnu(f)
    rows.append([f"blackbody {T}K"]+[round(col(m,a,b),3) for a,b in [("f062","f158"),("f087","f158"),("f106","f158"),("f129","f158"),("f158","f184")]])
hdr=["model","f062-f158","f087-f158","f106-f158","f129-f158","f158-f184"]
out="work/muse_qsolocus/results/theory_colours.csv"
os.makedirs(os.path.dirname(out),exist_ok=True)
with open(out,"w",newline="") as fh:
    w=csv.writer(fh); w.writerow(hdr); w.writerows(rows)
print(" ".join(hdr))
for r in rows: print(" ".join(str(x) for x in r))
