from direct import *
def measure(a,y,pref,n=5,window=.000015):
 def cost(p):
  A=X((a-a.mean())/p,n)
  r=y-A@np.linalg.lstsq(A,y,rcond=None)[0]
  return r@r
 return minimize_scalar(cost,bounds=(pref-window,pref+window),method='bounded',options={'xatol':1e-12}).x
groups=[old,~old,(~old)&(t<7800),t>=7800]
def fitgroup(k):
 a,y=t[k],m[k];best=period(a,y);A=X((a-a.mean())/best,7)
 c=np.linalg.lstsq(A,y,rcond=None)[0];r=y-A@c
 season=np.unique(np.floor((a-1800)/365.25),return_inverse=True)[1]
 p0=.988794
 null=X((a-a.mean())/p0,7)@c
 vals=[]
 for j in range(250):
  sign=rng.choice([-1,1],season.max()+1)[season]
  vals.append([measure(a,null+r*sign,p0),measure(a,y-r+r*sign,best)])
 return np.array(vals),measure(a,y,best)
out=[fitgroup(k) for k in groups]
for i,j in [(0,1),(2,3)]:
 d=(out[j][0]-out[i][0])*86400
 print('Observed seconds', (out[j][1]-out[i][1])*86400,'range stable and measured:',np.percentile(d,[0,2.5,50,97.5,100],axis=0))
 np.savetxt('extended/control%d.csv'%i,d,delimiter=',',header='constant,recovered')
# TESS with independent waveform. Equalise component amplitude per sector, 20 min bins.
def tessgroup(s):
 z=np.load('s%d.npz'%s);a=z['a'];f=z['flux']
 bins=(a-a[0])//.014
 a,y=np.array([(np.mean(a[bins==j]),np.median(f[bins==j])) for j in np.unique(bins)]).T
 y-=np.median(y);y/=np.percentile(y,90)-np.percentile(y,10)
 k=abs(y)<1.6
 return np.c_[a[k],y[k],a[k]*0+s]
a,y,s=np.vstack([tessgroup(s) for s in [1,27,28,67,68,94,95]]).T
for cut in [0,1,27,28,67,68,94,95]:
 k=s!=cut
 print('TESS except',cut,[round(measure(a[k],y[k],P,n,.000054),9) for n in (2,4,6)])

