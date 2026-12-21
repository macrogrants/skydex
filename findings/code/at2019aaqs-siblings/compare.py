from models import *
import numpy as np,pandas as pd
from scipy.optimize import least_squares
from scipy.interpolate import CubicSpline
from astropy.coordinates import SkyCoord
bands=['ztfg','ztfr','ztfi']
d=pd.read_csv('photometry.csv')
z=.08796
out=[]
for n in names:
 m=sn.Model(source=n);m.set(z=z)
 times=np.arange(m.mintime(),m.maxtime(),.25)
 yy=np.array([m.bandflux(b,times,zp=23.9,zpsys='ab') for b in bands])
 peak=times[(yy[0]+yy[1]).argmax()]
 yy=yy/yy[1].max()*100
 interp=CubicSpline(times-peak,yy,axis=1)
 for t0 in [58521.5,59872.5]:
    w=d[(d.t-t0).between(-14,41)&(d.e<4*d.e.median())].groupby(['night','b'],as_index=False).median(numeric_only=True)
    t=w.t.values-t0;y=w.y.values;e=np.hypot(w.e.values,.08*np.maximum(0,y));b=np.array([bands.index(i) for i in w.b])
    def fun(p):
        dt,stretch,mag,col=p
        phase=(t-dt)/stretch
        v=interp(np.clip(phase,times[0]-peak,times[-1]-peak))[b,np.arange(len(t))]
        v[phase<times[0]-peak]=0
        return (10**(-.4*(mag+col*np.array([1,0,-.7])[b]))*v-y)/e
    for split in [False,True]:
        if split and t0<59000:continue
        train=t<16 if split else np.ones(len(t),bool)
        sol=min([least_squares(lambda p:fun(p)[train],[dp,1,0,0],bounds=([-12,.65,-2,-.45],[12,1.55,2,.8])) for dp in [-6,0,6]],key=lambda r:r.cost)
        residual=fun(sol.x)
        out.append([n,t0,split,train.sum(),(~train).sum(),2*sol.cost,np.sum(residual[~train]**2),*sol.x])
r=pd.DataFrame(out,columns='name center split N hold chi pred dt stretch mag color'.split())
r.to_csv('models.csv',index=False)
for _,part in r.groupby(['center','split']):
 print(part.sort_values('chi').head(5).round(3).to_string(index=False))
 print('Ia',part[part.name=='hsiao'].values)
