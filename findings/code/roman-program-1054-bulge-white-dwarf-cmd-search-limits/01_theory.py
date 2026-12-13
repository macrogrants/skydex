import os
for _k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_k]="1"
import numpy as np, pandas as pd
OUT=os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),"work/muse_wdbulge/results")
PIV={"F062":0.62,"F087":0.877,"F106":1.06,"F129":1.29,"F146":1.46,"F158":1.58,"F184":1.84,"F213":2.13}
h=6.62607015e-34; c=299792458.0; kb=1.380649e-23
def colours(T):
    nu={k:c/(v*1e-6) for k,v in PIV.items()}
    B={k:(2*h*n**3/c**2)/(np.exp(h*n/(kb*T))-1) for k,n in nu.items()}
    m={k:-2.5*np.log10(B[k]) for k in B}  # AB up to a common constant
    return {f"{a}-{b}": m[a]-m[b] for a,b in [("F062","F184"),("F106","F158"),("F129","F158"),("F087","F158"),("F087","F213"),("F062","F158")]}
rows=[]
for T in [3500,4000,5000,6000,7000,8000,10000,12000,15000,20000,30000]:
    r=dict(T=T); r.update(colours(T)); rows.append(r)
df=pd.DataFrame(rows); df.to_csv(f"{OUT}/theory_colours.csv",index=False)
pd.set_option("display.width",200); print(df.round(3).to_string())
print("RJ limit (T=1e6):", {k:round(v,3) for k,v in colours(1e6).items()})
