import os
os.environ['OPENBLAS_NUM_THREADS']='1'
from clockfit import *
from scipy.optimize import minimize_scalar
import matplotlib.pyplot as plt
from pathlib import Path
D=np.genfromtxt('check.csv',delimiter=',',names=True)
fac=P*1440
print('N',D['n'].sum(),len(t),old.sum())
for key in ['linear','quadratic','small']:
 r=fac*(D['observed']-D[key]);print(key,r,np.median(abs(r)),np.mean(abs(r)),np.mean(r*r)**.5)
B,C,R=fit(2);grid=np.arange(4000)/4000;shape=X(grid+center(C))@C[:-1]
print('depths',np.ptp(shape),shape[2000]-min(shape),C[-1])
def offset(A,u):
 def loss(o):
  v=u-np.interp(A-o,grid,shape,period=1)
  return np.log1p(((v-np.median(v))/.02)**2).sum()
 return minimize_scalar(loss,method='bounded',bounds=(-.06,.13)).x
def times(mag,mode=0):
 out=[]
 for j in np.unique((t-1800)//365.25):
  k=((t-1800)//365.25==j)
  if mode:k&=np.cos(2*np.pi*(ph(t)-np.polyval(np.r_[B,0],(t-7500)/3000)-center(C)))*mode>0
  if k.sum()<25:continue
  out.append((t[k].mean(),offset(ph(t[k]),mag[k])))
 return np.array(out).T
def rate(a,v):return np.polyfit(a-7500,v,2)[0]*2*P**2*31557600
for mode in [0,1,-1]:
 a,v=times(m,mode);print(mode,len(a),rate(a,v),[round(rate(a[k],v[k]),4) for k in [a<5100,a>5100] if k.sum()>3])
 if not mode:
  rates=[rate(np.delete(a,j),np.delete(v,j)) for j in range(len(a))]
  print('delete year',min(rates),max(rates));np.savetxt('years.csv',np.c_[a,v],delimiter=',',header='date,cycles')
rng=np.random.default_rng(1095)
for b in [0,B[0]]:
 pred=np.interp(ph(t)-center(C)-np.polyval([b,B[1],0],(t-7500)/3000),grid,shape,period=1)+old*C[-1]
 vals=[rate(*times(pred+R*rng.choice([-1,1],len(t)))) for _ in range(25)]
 print('control',b,np.percentile(vals,[0,50,100]))
fig,ax=plt.subplots(2,1,figsize=(9,6.6),layout='constrained')
fig.suptitle('OGLE-SMC-ECL-01095    /    Eclipse timing',fontsize=16,weight='bold')
for i,l in enumerate(ax):
 u=np.linspace(2000 if i==0 else 8150,11000,600)
 for n,col,label in [(1,'#ae532e','Constant period'),(2,'#006f74','Changing period')]:
  b,c,_=fit(n);l.plot(u,fac*(center(c)+np.polyval(np.r_[b,0],(u-7500)/3000)),color=col,label=label)
 if not i:
  a,v=times(m);l.scatter(a,v*fac,c='#25425c',s=17,label='OGLE yearly fits')
 else:
  l.errorbar(D['date'],fac*D['observed'],yerr=fac*D['jackknife'],fmt='o',color='#25425c',label='TESS sectors')
  l.axvspan(t.max(),11000,color='#f7ebd9');l.text(10720,-4,'After OGLE',ha='center',fontsize=9)
 l.set_ylabel('Timing offset (min)');l.grid(alpha=.18);l.legend(frameon=False,ncol=3,fontsize=9)
 l.spines[['right','top']].set_visible(False)
ax[1].set_xlabel('Heliocentric Julian date − 2,450,000   •   reference period 0.9888049 days')
plt.savefig('timing.png',dpi=135)
