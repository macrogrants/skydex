"""HD 107693, run from any working directory. Python 3, numpy, scipy."""
from pathlib import Path
import csv, subprocess, sys
import numpy as np
from scipy.optimize import least_squares
from edge_tables import light
here=Path(__file__).resolve().parent
P=68.6264596098388
half=[(37,'fall',2316.55,-1,-.55,.55),(37,'rise',2318.8,1,-.40,.40),(101,'fall',4100.82,-1,-.30,.50),(101,'rise',4103.1,1,-.55,.55)]
def fit(t,y,center,sign,lo,hi,ramp=False):
    use=(t>center+lo)&(t<center+hi)
    x=t[use]-center
    f=y[use]/np.median(y[use])-1
    def err(a):
        b,depth,slope,mid,width=a
        phi=(x-mid)/width
        edge=np.clip(1.6*phi,-1,1) if ramp else np.tanh(phi*np.log(9))
        return b+depth*sign*edge/2+slope*x-f
    res=least_squares(err,[0,.026,0,0,.15],bounds=([-.2,-.1,-.2,-.25,.04],[.2,.1,.2,.25,.40]),loss='soft_l1',f_scale=.001)
    assert res.success
    return center+res.x[3]
for script in ['audit.py','decor.py']:
    subprocess.run([sys.executable,'-B',str(here/script)],check=True)
mid=[]
for s,edge,c,sign,lo,hi in half:
    d=light(s)
    z=[fit(d['time'],d[col].astype(float),c,sign,lo-delta,hi+delta,ramp) for col in ('a25','a35','a45','quad') for delta in [0,.08,-.08] for ramp in [False,True]]
    pred=2316.552+(s==101)*26*P if sign<0 else 4103.0896-(s==37)*26*P
    print(s,edge,'fit time, model range, forecast, residual (min)',*[round(x,5) for x in [z[0],min(z),max(z),pred,1440*(z[0]-pred)]])
    mid.append(z[0])
print('Widths at half depth (hours)',24*(mid[1]-mid[0]),24*(mid[3]-mid[2]))
with (here/'quality.csv').open() as fp:
    rows=list(csv.DictReader(fp))
for product in ['s101spoc.fits','s101qlp.fits']:
    rows1=[r for r in rows if r['product']==product]
    t=np.array([float(r['btjd']) for r in rows1])
    qual=np.array([int(r['quality']) for r in rows1])
    def field(key):return np.array([float(r[key] or 'nan') for r in rows1])
    for c,sign in [(2316.552+26*P,-1),(4103.0896,1)]:
        b=(t>c-.22)&(t<c-.1)
        a=(t>c+.1)&(t<c+.22)
        mask=(a|b)&np.isfinite(field('SAP_FLUX'))
        print(product,'forecast',round(c,4),'flags on usable SAP window samples',np.unique(qual[mask],return_counts=True))
        for key in ['SAP_FLUX','SAP_BKG','SYS_RM_FLUX','DET_FLUX','PDCSAP_FLUX']:
            q=field(key)
            if not (np.any(np.isfinite(q[a])) and np.any(np.isfinite(q[b]))):continue
            y,x=np.nanmedian(q[a]),np.nanmedian(q[b])
            print(key,'time-ordered change %',round(100*(y-x)/max(x,y),4))
