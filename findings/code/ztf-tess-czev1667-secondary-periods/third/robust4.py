from test import *
import pandas as pd
from scipy.optimize import least_squares
for k in ['czev','close']:
 j=json.loads((root/(k+'.dr4')).read_text());sid,f,g,p=targets[k]
 d=pd.DataFrame(j['columns']);d=d[(d.q_g&63==0)&(d.g_n_obs>=5)&np.isfinite(d.g_mag)]
 t=d.bjd_tdb_g.values-2457000;y=-1000*d.g_mag.values;y-=y.mean()
 w=t[:,None]*np.array([f,2*f,3*f,g])*2*np.pi;X=np.column_stack([np.ones(len(t)),np.sin(w),np.cos(w)])
 b=np.linalg.lstsq(X,y,rcond=None)[0]
 def output(b):
  B=b[4]+1j*b[8];return np.round([abs(B),np.angle(B)/2/np.pi],4)
 mad=np.median(abs(y-X@b))*1.4826
 print(k,'MAD',mad,'soft L1',output(least_squares(lambda b:y-X@b,b,loss='soft_l1',f_scale=mad).x))
 for err in [d.g_mag_err.values*1000,np.maximum(d.g_mag_err.values*1000,5)]:
  print('weighted',output(np.linalg.lstsq(X/err[:,None],y/err,rcond=None)[0]))
 m=abs(y-X@b)<4*mad;print('4 MAD',m.sum(),calc(t[m],y[m],f,g,p))
