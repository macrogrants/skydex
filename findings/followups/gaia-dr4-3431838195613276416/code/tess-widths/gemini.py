import zipfile,io,glob
import numpy as np
from astropy.io import fits
from astropy.wcs import WCS
from scipy.optimize import least_squares
def read(fn):
    with zipfile.ZipFile(fn) as z, fits.open(io.BytesIO(z.read(z.namelist()[0]))) as h:
        d=h[1].data
        assert h[1].header['TIMESYS']=='TDB' and h[1].header['BJDREFI']==2457000
        x,y=WCS(h[2].header).world_to_pixel_values(95.168764,25.367277)
        f=d['FLUX'].astype(float).reshape(-1,81)
        ok=(d['QUALITY']==0)&np.isfinite(f).all(1)&np.isfinite(d['TIME'])
        t=d['TIME'][ok]+56999.5
        f=f[ok]
    scene=np.median(f,axis=0)
    f-=scene
    bg=np.median(f,axis=1)
    f-=bg[:,None]
    Y,X=np.indices((9,9))
    dist=np.hypot(X-x,Y-y).ravel()
    w=np.exp(-.5*(dist/.8)**2)
    return t,f,w/w.sum(),dist,bg,scene
P=30.398847
T=60666.22231

def solve(u,y,deg=1):
    # Parameters: center, full width at half depth, ingress / FWHM, depth, baseline
    def template(z):
        c,w,r=z[:3]
        return np.clip(.5+(.5*w-abs(u-c))/(r*w),0,1)
    def model(z):return np.polyval(z[4:],u)-z[3]*template(z)
    z=[0,.20,.8,1.4]+[0]*deg+[np.median(y)]
    bounds=([-.18,.06,.15,0]+[-np.inf]*(deg+1),[.18,.52,1,10]+[np.inf]*(deg+1))
    r=least_squares(lambda z:model(z)-y,z,bounds=bounds,loss="soft_l1",f_scale=.5)
    return r.x,model(r.x),template(r.x)

import requests,hashlib,csv
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
urls={1751: 'https://mast.stsci.edu/tesscut/api/v0.1/astrocut?ra=95.168764&dec=25.367277&x=9&y=9&units=px&sector=1751', 43: 'https://mast.stsci.edu/tesscut/api/v0.1/astrocut?ra=95.168764&dec=25.367277&x=9&y=9&units=px&sector=43', 44: 'https://mast.stsci.edu/tesscut/api/v0.1/astrocut?ra=95.168764&dec=25.367277&x=9&y=9&units=px&sector=44', 45: 'https://mast.stsci.edu/tesscut/api/v0.1/astrocut?ra=95.168764&dec=25.367277&x=9&y=9&units=px&sector=45', 71: 'https://mast.stsci.edu/tesscut/api/v0.1/astrocut?sector=71&ra=95.168764&dec=25.367277&x=9&y=9&units=px', 72: 'https://mast.stsci.edu/tesscut/api/v0.1/astrocut?sector=72&ra=95.168764&dec=25.367277&x=9&y=9&units=px'}
# S44 loses the primary egress and S72 ends before the secondary.
events=[(43,-39,0),(43,-39,.47701),(45,-37,0),(45,-38,.47701),
        (71,-14,0),(71,-14,.47701),(72,-13,0),(1751,13,0)]
fig,axes=plt.subplots(4,2,figsize=(9,8),layout='constrained',sharex=True)
rng=np.random.default_rng(343183)
rows=[]
for sector,url in urls.items():
    fn=Path(f'343183_s{sector}.zip')
    if not fn.exists():
        response=requests.get(url,timeout=150)
        response.raise_for_status()
        assert zipfile.is_zipfile(io.BytesIO(response.content))
        fn.write_bytes(response.content)
    print(fn,hashlib.sha256(fn.read_bytes()).hexdigest())
    t,f,w,dist,bg,scene=read(fn)
    for n in np.unique(np.rint((t-T)/P)):
        for ph in (0,.47701):
            off=t-T-(n+ph)*P
            if abs(off).min()<1:
                print('coverage',sector,n,ph,*[int(np.sum((off>l)&(off<r))) for l,r in [(-.55,-.30),(-.30,.30),(.30,.55)]])
    for i,(s,n,ph) in enumerate(events):
        if sector!=s:continue
        m=T+(n+ph)*P
        for win,deg in [(.55,1),(.7,1),(.7,2),(.9,1)]:
            j=abs(t-m)<win
            u=t[j]-m
            y=f[j]@w
            z,model,h=solve(u,y,deg)
            a=np.column_stack([np.vander(u,deg+1),-h])
            b=np.linalg.lstsq(a,f[j],rcond=None)[0]
            rms=np.std(f[j]-a@b,axis=0)
            row=dict(sector=s,cycle=n,phase=ph,window=win,degree=deg,mid=m+z[0],hours=24*z[1],
                     depth=z[3],peak_px=dist[b[-1].argmax()],standardized_px=dist[(b[-1]/rms).argmax()])
            rows.append(row)
            if win!=.55:continue
            # Circular moving blocks, approximately 30 minutes per block.
            size=int(round(.5/24/np.median(np.diff(u))))
            indices=(rng.integers(len(y),size=(200,(len(y)+size-1)//size,1))+np.arange(size))%len(y)
            draws=np.array([solve(u,model+(y-model)[ix])[0][:2] for ix in indices.reshape(200,-1)[:,:len(y)]])
            row.update(mid_sd_min=draws[:,0].std()*1440,width_sd_hr=draws[:,1].std()*24)
            ax=axes.flat[i]
            base=np.polyval(z[4:],u)
            ax.scatter(u*24,y-base,s=5,alpha=.45,color='#325c79')
            ax.plot(u*24,model-base,color='#ae4a1c',lw=2)
            ax.axvline(0,ls=':',color='#666666')
            kind='Secondary' if ph else 'Primary'
            ax.set_title(f'S{s}  /  {kind}  /  {24*z[1]:.2f} h at half depth',fontsize=10)
            if i%2==0:ax.set_ylabel('Weighted e-/s')
            if i>=6:ax.set_xlabel('Hours from ZTF prediction')
            print('fit',s,n,ph,*[round(float(v),5) for v in list(row.values())[5:]])
            if ph:
                # Same profile tested at the circular prediction against a local linear baseline.
                v=t-(T+(n+.5)*P)
                mask=abs(v)<.43
                if mask.sum()>10:
                    h0=np.clip(.5+(.5*z[1]-abs(v[mask]))/(z[1]*z[2]),0,1)
                    print('phase 0.5 deficit',np.linalg.lstsq(np.column_stack([v[mask],np.ones(mask.sum()),-h0]),f[mask]@w,rcond=None)[0][2])
with open('events.csv','w',newline='') as out:
    writer=csv.DictWriter(out,fieldnames=rows[0])
    writer.writeheader()
    writer.writerows(rows)
fig.savefig('gemini.jpg',dpi=110,pil_kwargs={'quality':75})
for r in rows:
    if r['phase'] and r['window']==.55:
        primary=next(q for q in rows if q['sector']==r['sector'] and not q['phase'] and q['window']==.55)
        phase=(r['mid']-primary['mid'])/P+primary['cycle']-r['cycle']
        print('phase and hours early',r['sector'],phase,(.5-phase)*24*P)
