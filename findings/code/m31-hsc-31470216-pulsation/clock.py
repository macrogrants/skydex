"""Check HSC 31470216. Add --fit to refit the timing with NumPy."""
import csv,sys
from itertools import permutations
from statistics import mean,median
from pathlib import Path
from math import cos,tau,sqrt
D=Path(__file__).resolve().parent
def read(name):
    with (D/(name+'.csv')).open() as f:
        return list(csv.DictReader(f))
def group(rows,key):
    out={}
    for r in rows:
        out.setdefault(key(r),[]).append(r)
    return sorted(out.items())
def collapse(rows,key,value,op):
    return [(k,op(float(r['mjd']) for r in g),op(float(r[value]) for r in g)) for k,g in group(rows,key)]
def center(x):
    m=mean(x)
    return [v-m for v in x]
def corr(x,y):
    return sum(a*b for a,b in zip(x,y))/sqrt(sum(a*a for a in x)*sum(b*b for b in y))
ref=56108.8663
h=read('hubble')
z=read('ztf')
ps=[r for r in read('panstarrs') if r['used']=='1']
Z=collapse(z,lambda r:int(r['exp'][:6]),'flux',median)
H=collapse(h,lambda r:max('2003-10-28',r['date']),'res',mean)
data={b:collapse(g,lambda r:int(float(r['mjd'])),'res',median) for b,g in group(ps,lambda r:r['band'])}
data.update(H=H,E=H[:-1],Z=Z)
assert len(z)==167 and len(Z)==41 and len(ps)==40
assert len(set(int(float(r['mjd'])) for r in ps))==23
assert [round(100*float(r['mid'])) for r in h[1:]]==[100,19,180,20]
yr=[(m-4)//100 for m,t,y in Z]
seasons=sorted(set(yr))
obs=center([y for m,t,y in Z])
def test(p,phi,years=seasons):
    shift=dict(zip(seasons,years))
    x=[cos(tau*((t-ref+365.25*(shift[u]-u))/p-phi)) for u,(_,t,_) in zip(yr,Z)]
    return corr(center(x),obs),x
r,x=test(323.7,.46)
hi,lo=[median(y for v,(_,t,y) in zip(x,Z) if sign*v>.5) for sign in [1,-1]]
count=sum(test(323.7,.46,k)[0]>=r-1e-12 for k in permutations(seasons))
assert len(seasons)==7 and count==14 and round(r,3)==.584 and round(hi-lo,2)==8.74
print("ZTF correlation, bright minus faint (microJy), permutations at least as high out of 5040",r,hi-lo,count)
for row in read('timing'):
    assert abs(test(float(row['P']),float(row['phase']))[0]-float(row['Zcorr']))<.00001
a=next(row for row in read('positions') if row['HSC']=='31470216')
assert a['id120']=='38613' and round(float(a['d120']),3)==.255
print('POINT-AGAPE raw and corrected separation in arcsec',a['raw'],a['d120'])
if '--fit' not in sys.argv:
    sys.exit(0)
import numpy as np
P=np.arange(900,8010)/10.
theta=tau*np.arange(100)/100.
t0=ref
def scores(t,y,P,theta):
 a=(t-t0)[None,:]*2*np.pi/P[:,None]
 x=np.cos(a);v=np.sin(a);x-=x.mean(1)[:,None];v-=v.mean(1)[:,None]
 f=y-y.mean()
 u,w=np.cos(theta),np.sin(theta)
 numer=(x@f)[:,None]*u+(v@f)[:,None]*w
 den=(x*x).sum(1)[:,None]*u**2+2*(x*v).sum(1)[:,None]*u*w+(v*v).sum(1)[:,None]*w**2
 return np.maximum(numer,0.)**2/((f@f)*den+1e-12)
s={k:scores(*np.array([(t,y) for _,t,y in rows]).T,P,theta) for k,rows in data.items()}
for keys,expected in [('izy',326.4),('izyE',323.7),('izyH',323.4),('Z',316.4),('izyHZ',321.7),('zyE',388.)]:
    q=sum(s[k] for k in keys)/len(keys)
    i,j=np.unravel_index(q.argmax(),q.shape)
    print(keys,P[i],j/100,q[i,j],test(P[i],j/100)[0])
    assert abs(P[i]-expected)<.51
