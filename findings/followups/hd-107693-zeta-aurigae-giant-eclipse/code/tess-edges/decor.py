"""TESS 37 wing correction based on the brightest simultaneously measured field peak."""
import numpy as np
from scipy.optimize import least_squares
from edge_tables import light
d=light(37);t=d['time']
c1,c2=2316.552,4103.0896-26*68.6264596098388
def relative(x):return np.log(x/np.median(x))
sky=d['sky']; tar=relative(d['a25'])
q=relative(d['wing0']/d['whole0'])
ens=np.median(np.array([relative(d[f'wing{k}']/d[f'whole{k}']) for k in [0,1,2,3,4]]),axis=0)
train=(t<c1-.4)|(t>c2+.4)
def step(z,c):
 high=(t>c+.10)&(t<c+.22);low=(t>c-.22)&(t<c-.10)
 if min(high.sum(),low.sum())<10:return np.nan
 a,b=np.median(np.exp(z[high])),np.median(np.exp(z[low]))
 return 100*(a-b)/max(a,b)
def fit(u,mask):
 xx=np.column_stack([np.ones(len(t)),u])
 reg=least_squares(lambda a:xx[mask]@a-tar[mask],[0.,1.],loss='soft_l1',f_scale=.001)
 return tar-xx@reg.x,reg.x[1]
def report(name,z):
 trials=np.arange(t.min(),t.max(),.025)
 dx=np.array([abs(step(z,i)) if min(abs(i-c1),abs(i-c2))>.42 else np.nan for i in trials])
 print(name,'initial, ingress, egress (%), max placebo (%), time',np.round([step(z,i) for i in [t.min()+.175,c1,c2]]+[np.nanmax(dx),trials[np.nanargmax(dx)]],5))
report('raw',tar)
report('wing to whole',q)
for name,u in [('bright',q),('ensemble',ens)]:
 for label,mask in [('all_OOE',train),('second_orbit',t>2320),('first_until_2316',t<2316),('exclude_start',train&(t>2308))]:
  z,a=fit(u,mask)
  report(name+' '+label+' slope '+str(round(a,4)),z)
  if name=='bright' and label=='all_OOE':
   for lo,hi in [(2314.,2316.2),(2316.8,2318.55),(2318.93,2319.03),(2321,2324)]:
    w=(t>=lo)&(t<=hi);vals=(np.exp(z[w])-1)*100
    print(lo,hi,w.sum(),'median, MAD (%)',round(np.median(vals),4),round(np.median(np.abs(vals-np.median(vals))),4))
