"""Reproduce the candidate's tests using the measured series. No network access."""
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.signal import find_peaks
from scipy.stats import beta
import sys
ROOT=Path.cwd()
sys.path.insert(0,str(ROOT))
from direct import FREQ, PEAK, T0, solve as pixel_fit, matches

def table(name):
    t=pd.read_csv(ROOT.parent/name)
    return t[t.region.eq(int(ROOT.name))].drop(columns='region').reset_index(drop=True)

PRED=table('predicted.csv')
ID=int(PRED.id.iloc[0])
F0=float(PRED.coarse.iloc[0])
assert PRED.coarse.nunique()==1 and int(ROOT.name)==ID

def arrays(b,col,ex='normal'):
 sub=b[np.isfinite(b[col])]
 t=sub.t.to_numpy()
 y=sub[col].to_numpy()
 base=pd.get_dummies(sub.filt).values.astype(float)
 if ex=='repeat':base=pd.get_dummies(sub.i%12).values.astype(float)
 base=np.column_stack([base,t-t.mean()])
 return t,y,base
def solve(b,col,grid,ex='normal'):
 t,y,x=arrays(b,col,ex)
 r0=y-x@np.linalg.lstsq(x,y,rcond=None)[0]
 out=[]
 for f in grid:
  m=np.column_stack([x,np.cos(2*np.pi*f*t),np.sin(2*np.pi*f*t)])
  bet=np.linalg.lstsq(m,y,rcond=None)[0]
  r=y-m@bet
  out.append([f,(r0@r0/(r@r)-1)*(len(t)-len(bet))/2,np.arctan2(bet[-1],bet[-2])/(2*np.pi)%1,np.linalg.norm(bet[-2:])])
 return pd.DataFrame(out,columns=['freq','F','phase','amp'])
def flip(b,block,n,seed):
 grid=F0+np.arange(-10,11)*.05
 t,y,x=arrays(b,'flux')
 z=b.i[np.isfinite(b.flux)].to_numpy()//block
 z=np.unique(z,return_inverse=True)[1]
 q=np.linalg.qr(x,mode='reduced')[0]
 v=y-q@(q.T@y)
 d=np.eye(1+z.max())[z]*v[:,None]
 c=d.T@q
 a=np.column_stack([np.cos(2*np.pi*t[:,None]*grid),np.sin(2*np.pi*t[:,None]*grid)])
 a=a-q@(q.T@a)
 p=[]
 for i in range(len(grid)):
  w=np.linalg.qr(a[:,[i,i+len(grid)]],mode='reduced')[0]
  p.append(d.T@w)
 pr=np.column_stack(p)
 df=len(t)-x.shape[1]-2
 def fast(s):
  rss0=v@v-np.square(s@c).sum(axis=1)
  signal=np.square(s@pr).reshape(len(s),len(grid),2).sum(axis=2)
  return df/2*signal/(rss0[:,None]-signal)
 rng=np.random.default_rng(seed)
 signs=rng.choice([-1.,1.],size=(4,len(c)))
 signs[0]=1.
 for s,w in zip(signs,fast(signs)):
  chk=b[np.isfinite(b.flux)].copy()
  chk['flux']=s[z]*v
  assert np.allclose(w,solve(chk,'flux',grid).F,rtol=1.e-8,atol=1.e-8)
 obs=fast(signs[:1]).max()
 assert np.isclose(obs,solve(b,'flux',grid).F.max())
 count=0;worst=0
 for i in range(0,n,5000):
  u=2.*rng.integers(0,2,size=(min(5000,n-i),len(c)),dtype=np.int8)-1.
  peaks=fast(u).max(axis=1)
  count+=int(np.sum(peaks>=obs-1.e-8))
  worst=max(worst,peaks.max())
 upper=beta.ppf(.99,count+1,n-count) if count<n else 1.
 return dict(length=block,groups=len(c),draws=n,exceed=count,actual=obs,maximum=worst,bound=upper,adjusted=min(1.,upper*67*2*2),adjusted_all=upper*332,passed=upper*332<.01)
def intervals(b):
    # Conditional descriptive spread at the selected common frequency.
    # Resample scheduled groups of 12 exposures within this visit.
    t,y,x=arrays(b,'flux')
    z=b.i[np.isfinite(b.flux)].to_numpy()//12
    m=np.column_stack([x,np.cos(2*np.pi*FREQ*t),np.sin(2*np.pi*FREQ*t)])
    rng=np.random.default_rng(2026121404)
    groups=[np.flatnonzero(z==k) for k in np.unique(z)]
    amps=[]
    for _ in range(2000):
        i=np.concatenate([groups[k] for k in rng.integers(len(groups),size=len(groups))])
        c=np.linalg.lstsq(m[i],y[i],rcond=None)[0]
        amps.append(np.linalg.norm(c[-2:]))
    return np.percentile(amps,[2.5,97.5])

def raw_check(data):
    # A separate, minimal extraction check from raw catalog values, no comparison stars.
    for e in 'DAB':
        b=data[(data.epoch==e)&data.flux.notna()].copy()
        for c in ('psf_flux','aper02_flux'):
            b['raw']=b[c]/b.groupby('filt')[c].transform('median')-1
            q=solve(b,'raw',[FREQ]).iloc[0]
            print('Target only',e,c,round(q.F,4),round(q.phase,4),round(q.amp,5))

def bins(b):
    # Only observations contribute. Plot the mean measured phase and fractional light per bin.
    phase=(b.t*FREQ)%1
    v=pd.DataFrame(dict(phase=phase,percent=b.flux*100)).dropna()
    return v.groupby(np.floor(v.phase*20)).mean().round(5).values.tolist()

def timing(data):
    grid=F0+np.arange(-1000,1001)*.0005
    fits={}
    for e in 'DAB':
        b=data[data.epoch==e]
        print('Visit',e,'readings',b.flux.count())
        if e!='D':
            a=solve(b,'flux',F0+.05*np.arange(-10,11))
            best=a.iloc[a.F.argmax()]
            print('Grid maximum',best.to_dict())
            ref=PRED[PRED.epoch.eq(e)].iloc[0]
            assert np.isclose(best.F,ref.F,rtol=1.e-6) and np.isclose(best.freq,ref.freq) and ref.passed
            print('Aperture',solve(b,'aper',[best.freq]).iloc[0].to_dict())
        h=fits[e]=solve(b,'flux',grid)
        print('Common rate',h[np.isclose(h.freq,FREQ,rtol=0,atol=1.e-9)].iloc[0].to_dict())
        print('Conditional amplitude interval',intervals(b))
    d=np.maximum.reduce([abs((fits[e].phase-fits['A'].phase+.5)%1-.5) for e in 'DB'])
    strength=np.minimum.reduce([h.F/h.F.max() for h in fits.values()])
    take=(d<=.12)&(strength>=.5)
    peaks=find_peaks(np.where(take,1-d,0.))[0]
    print('Compatible grid points',sum(take),'rates',grid[peaks])
    assert abs(grid[np.where(take,d,1.).argmin()]-FREQ)<1.e-8
    for n in (12,24):
        res=flip(data[data.epoch=='B'],n,1000000,2026121449+ID+n)
        print('Block check',res)
        ref=table('blocks.csv').set_index('length').loc[n]
        assert res['exceed']==ref.exceed and np.isclose(res['maximum'],ref.maximum,rtol=1.e-6) and res['passed']

def pixels():
    from spatial import fitgrid
    tab=pd.read_csv(ROOT/'pixels.csv')
    maps=table('maps.csv')
    controls=table('comparison.csv')
    for ep in 'AB':
        b=tab[tab.epoch==ep]
        for col in ('smooth','circle'):
            u=b[col+'_uncut'].to_numpy()
            bound=5*max(.003,1.4826*np.nanmedian(np.abs(u)))
            fit,_=pixel_fit(b.t.to_numpy(),np.clip(u,-bound,bound),b.x.to_numpy(),b.y.to_numpy())
            c=controls[(controls.epoch==ep)&(controls.method==col)&(controls.n>=120)&(controls.id!=ID)]
            print(ep,col,fit,'controls',len(c),'at least as strong',int((c.F>=fit['F']).sum()),'pass',matches(fit) and len(c)>=30)
            assert len(c)>=30 and (c.F<fit['F']).all() and matches(fit)
        pos=fitgrid(maps[maps.epoch==ep].value.to_numpy())
        print(ep,'dx, dy, radial offset (pixels)',*pos[:2],np.linalg.norm(pos[:2]))


        if ID==12491:
            assert np.linalg.norm(pos[:2])>1
        else:
            assert np.linalg.norm(pos[:2])<1
        expected=table('location.csv').query("epoch==@ep and variant=='base'").iloc[0]
        np.testing.assert_allclose(pos[:2], [expected.dx,expected.dy],atol=1.e-4)

def blend():
    b=table('blend.csv')
    for e in 'AB':
        q=b[b.epoch.eq(e)].dropna()
        t=q.t.values
        x=np.column_stack([np.ones(len(t)),t-t.mean(),q[['c1','c2','c3']].values])
        y=q.flux.values
        w=2*np.pi*t*FREQ
        X=np.c_[x,np.cos(w),np.sin(w)]
        u=y-x@np.linalg.lstsq(x,y,rcond=None)[0]
        beta=np.linalg.lstsq(X,y,rcond=None)[0]
        r=y-X@beta
        print(e,'Three neighbors',len(t),'F',(u@u/(r@r)-1)*(len(t)-X.shape[1])/2,'peak',np.arctan2(beta[-1],beta[-2])/(2*np.pi)%1)

if __name__=='__main__':
    data=pd.read_csv(ROOT/'light.csv')
    print(ID,'dominant rate',FREQ,'cycle in minutes',1440/FREQ)
    assert data.key.is_unique and np.allclose(data.t,data.mjd-T0,rtol=0,atol=1e-8)
    raw_check(data)
    timing(data)
    pixels()
    blend()
