"""Reproduce the candidate's tests using the measured series. No network access."""
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.signal import find_peaks
from scipy.stats import beta
from direct import FREQ, PEAK, T0, solve as pixel_fit, matches

ROOT = Path(__file__).resolve().parent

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
 grid=22.8+np.arange(-10,11)*.05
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
 return dict(length=block,groups=len(c),draws=n,exceed=count,actual=obs,maximum=worst,bound=upper,adjusted=min(1.,upper*44*2*2),passed=upper*176<.01)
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
    grid=np.arange(44600,46601)/2000
    fits={}
    for e in 'DAB':
        b=data[data.epoch==e]
        print('Visit',e,'readings',b.flux.count())
        if e!='D':
            a=solve(b,'flux',22.8+.05*np.arange(-10,11))
            best=a.iloc[a.F.argmax()]
            print('Grid maximum',best.to_dict())
            print('Aperture',solve(b,'aper',[best.freq]).iloc[0].to_dict())
        h=fits[e]=solve(b,'flux',grid)
        print('Common rate',h[h.freq==FREQ].iloc[0].to_dict())
        print('Conditional amplitude interval',intervals(b))
    d=np.maximum.reduce([abs((fits[e].phase-fits['A'].phase+.5)%1-.5) for e in 'DB'])
    strength=np.minimum.reduce([h.F/h.F.max() for h in fits.values()])
    take=(d<.12)&(strength>=.5)
    peaks=find_peaks(np.where(take,1-d,0.))[0]
    print('Compatible grid points',sum(take),'rates',grid[peaks])
    for n in (12,24):
        print('Block check',flip(data[data.epoch=='B'],n,500000,20261214+n))

def pixels():
    from spatial import fitgrid
    tab=pd.read_csv(ROOT/'pixels.csv')
    maps=pd.read_csv(ROOT/'maps.csv')
    controls=pd.read_csv(ROOT/'comparison.csv')
    for ep in 'AB':
        b=tab[tab.epoch==ep]
        for col in ('smooth','circle'):
            u=b[col+'_uncut'].to_numpy()
            bound=5*max(.003,1.4826*np.nanmedian(np.abs(u)))
            fit,_=pixel_fit(b.t.to_numpy(),np.clip(u,-bound,bound),b.x.to_numpy(),b.y.to_numpy())
            c=controls[(controls.epoch==ep)&(controls.method==col)&(controls.n>=120)&(controls.id!=63341)]
            print(ep,col,fit,'controls',len(c),'at least as strong',int((c.F>=fit['F']).sum()),'pass',matches(fit) and len(c)>=30)
        pos=fitgrid(maps[maps.epoch==ep].value.to_numpy())
        print(ep,'dx, dy, radial offset (pixels)',*pos[:2],np.linalg.norm(pos[:2]))

def october():
    g=pd.read_csv(ROOT/'october.csv')
    g=g[np.isfinite(g.corrected)].copy()
    if g.empty:
        print('No usable catalog measurements in October')
        return
    v=pd.get_dummies(g.filt,dtype=float).values
    t=g.hdr_mjd_mid.to_numpy()-T0
    y=g.corrected.to_numpy()
    a=2*np.pi*(t*FREQ-PEAK)
    w=np.cos(a)
    w-=v@np.linalg.lstsq(v,w,rcond=None)[0]
    sign=w@y/(w@w)
    resid=y-v@np.linalg.lstsq(v,y,rcond=None)[0]-sign*w
    print('October diagnostic',len(t),'signed amplitude',sign,'formal error',np.sqrt((resid@resid)/((len(t)-v.shape[1]-1)*(w@w))))

if __name__=='__main__':
    data=pd.read_csv(ROOT/'light.csv')
    raw_check(data)
    timing(data)
    if (ROOT/'pixels.csv').exists():pixels()
    october()
    from earlier_check import report
    late=report(pd.read_csv(ROOT/'earlier.csv'))
    print(late[late['sample']=='main'].round(6).to_string(index=False))
    import blend
    blend.report()
