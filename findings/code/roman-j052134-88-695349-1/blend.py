from pathlib import Path
import numpy as np,pandas as pd
def fit(t,flux,ref):
    cols=[np.ones(len(t)),t-t.mean()]
    if ref is not None:cols.extend(ref.T)
    z=np.column_stack(cols)
    w=2*np.pi*22.8155*t
    m=np.c_[z,np.cos(w),np.sin(w)]
    b=np.linalg.lstsq(m,flux,rcond=None)[0]
    a=flux-z@np.linalg.lstsq(z,flux,rcond=None)[0]
    r=flux-m@b
    return ((a@a)/(r@r)-1)*(len(t)-len(b))/2,np.hypot(*b[-2:]),np.arctan2(b[-1],b[-2])/(2*np.pi)%1

def report():
    data=pd.read_csv(Path(__file__).with_name('blend.csv'))
    for e,a in data.groupby('visit'):
        for k in [[],['43033'],['43033','43110','43135']]:
            for col in ['flux','aper']:
                print(e,len(a),k,col,np.round(fit(a.t.to_numpy(),a[col].to_numpy(),
                       a[k].values if k else None),6))

if __name__=='__main__':
    report()
