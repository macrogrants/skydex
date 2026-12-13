import numpy as np,zipfile,io,csv
from pathlib import Path
from astropy.time import Time
from astropy.io import fits
from astropy.wcs import WCS
from scipy.ndimage import median_filter
def read(key,s,ra,dec,cam=0):
    with zipfile.ZipFile(fetch(key,s)) as z, fits.open(io.BytesIO(z.read(sorted(z.namelist())[cam]))) as h:
        assert h[1].header['BJDREFI']==2457000 and h[1].header['TIMESYS']=='TDB' and h[1].header['SECTOR']==s
        d=h[1].data
        x,y=WCS(h[2].header).world_to_pixel_values(ra,dec)
        f=d['FLUX'].astype(float).reshape(-1,81)
        good=(d['QUALITY']==0)&np.isfinite(f).all(axis=1)&np.isfinite(d['TIME'])
        t=Time(d['TIME'][good]+2457000,format='jd',scale='tdb').tcb.mjd
        f=f[good]
    f-=np.median(f,axis=0)
    bg=np.median(f,axis=1)
    good=bg<np.percentile(bg,90)
    t=t[good]
    f=(f-bg[:,None])[good]
    f-=median_filter(f,(25,1),mode='nearest')
    sig=np.median(abs(f),axis=0)*1.4826
    f=np.clip(f,-6*sig,6*sig)
    Y,X=np.indices((9,9))
    dist=np.hypot(X-x,Y-y).ravel()
    w=np.exp(-.5*(dist/.75)**2)
    a=f@(w/w.sum())
    print(s,len(t),t[0],t[-1],x,y,a.std())
    return t,a,f,dist

import requests, hashlib, os
def fetch(key,s):
    name=f'{key}_s{s}.zip'
    path=Path(os.environ.get('TESS_CACHE','tess-cache'))/name
    path.parent.mkdir(exist_ok=True,parents=True)
    url=urls[name]
    if not path.exists():
        response=requests.get(url,timeout=150)
        response.raise_for_status()
        assert zipfile.is_zipfile(io.BytesIO(response.content))
        path.write_bytes(response.content)
    print(name,hashlib.sha256(path.read_bytes()).hexdigest())
    return path

urls={
    "535692_s111.zip": "https://mast.stsci.edu/tesscut/api/v0.1/astrocut?ra=152.61320949389264&dec=-52.21117531967358&x=9&y=9&units=px&sector=111",
    "535692_s63.zip": "https://mast.stsci.edu/tesscut/api/v0.1/astrocut?ra=152.61320949389264&dec=-52.21117531967358&x=9&y=9&units=px&sector=63",
    "535692_s90.zip": "https://mast.stsci.edu/tesscut/api/v0.1/astrocut?ra=152.61320949389264&dec=-52.21117531967358&x=9&y=9&units=px&sector=90",
    "535692_s99.zip": "https://mast.stsci.edu/tesscut/api/v0.1/astrocut?ra=152.61320949389264&dec=-52.21117531967358&x=9&y=9&units=px&sector=99",
    "537124_s100.zip": "https://mast.stsci.edu/tesscut/api/v0.1/astrocut?ra=178.78703471539492&dec=-48.34279626669654&x=9&y=9&units=px&sector=100",
    "537124_s101.zip": "https://mast.stsci.edu/tesscut/api/v0.1/astrocut?ra=178.78703471539492&dec=-48.34279626669654&x=9&y=9&units=px&sector=101",
    "537124_s111.zip": "https://mast.stsci.edu/tesscut/api/v0.1/astrocut?ra=178.78703471539492&dec=-48.34279626669654&x=9&y=9&units=px&sector=111",
    "537124_s64.zip": "https://mast.stsci.edu/tesscut/api/v0.1/astrocut?ra=178.78703471539492&dec=-48.34279626669654&x=9&y=9&units=px&sector=64",
    "537124_s90.zip": "https://mast.stsci.edu/tesscut/api/v0.1/astrocut?ra=178.78703471539492&dec=-48.34279626669654&x=9&y=9&units=px&sector=90",
    "537124_s99.zip": "https://mast.stsci.edu/tesscut/api/v0.1/astrocut?ra=178.78703471539492&dec=-48.34279626669654&x=9&y=9&units=px&sector=99",
    "580593_s100.zip": "https://mast.stsci.edu/tesscut/api/v0.1/astrocut?ra=251.33306076808893&dec=-72.38968731041274&x=9&y=9&units=px&sector=100",
    "580593_s101.zip": "https://mast.stsci.edu/tesscut/api/v0.1/astrocut?ra=251.33306076808893&dec=-72.38968731041274&x=9&y=9&units=px&sector=101",
    "580593_s102.zip": "https://mast.stsci.edu/tesscut/api/v0.1/astrocut?ra=251.33306076808893&dec=-72.38968731041274&x=9&y=9&units=px&sector=102",
    "580593_s103.zip": "https://mast.stsci.edu/tesscut/api/v0.1/astrocut?ra=251.33306076808893&dec=-72.38968731041274&x=9&y=9&units=px&sector=103",
    "580593_s66.zip": "https://mast.stsci.edu/tesscut/api/v0.1/astrocut?ra=251.33306076808893&dec=-72.38968731041274&x=9&y=9&units=px&sector=66",
    "580593_s93.zip": "https://mast.stsci.edu/tesscut/api/v0.1/astrocut?ra=251.33306076808893&dec=-72.38968731041274&x=9&y=9&units=px&sector=93",
    "592309_s103.zip": "https://mast.stsci.edu/tesscut/api/v0.1/astrocut?ra=260.15699824138983&dec=-54.71965664178468&x=9&y=9&units=px&sector=103",
    "592309_s104.zip": "https://mast.stsci.edu/tesscut/api/v0.1/astrocut?ra=260.15699824138983&dec=-54.71965664178468&x=9&y=9&units=px&sector=104",
    "592309_s39.zip": "https://mast.stsci.edu/tesscut/api/v0.1/astrocut?ra=260.15699824138983&dec=-54.71965664178468&x=9&y=9&units=px&sector=39",
    "592309_s66.zip": "https://mast.stsci.edu/tesscut/api/v0.1/astrocut?ra=260.15699824138983&dec=-54.71965664178468&x=9&y=9&units=px&sector=66",
    "592309_s93.zip": "https://mast.stsci.edu/tesscut/api/v0.1/astrocut?ra=260.15699824138983&dec=-54.71965664178468&x=9&y=9&units=px&sector=93"
}
def load(s):return read('592309',s,260.15699824138983,-54.71965664178468)
g=np.array([57315.44811888,57589.78626307,58336.11184239])
def aliases():
    out=[]
    for n in range(511,25517):
        p=(g[2]-g[0])/n
        m=round((g[1]-g[0])/p)
        if abs(g[1]-g[0]-m*p)*1440>12:continue
        x=np.array([0,m,n])
        p,t0=np.polyfit(x,g,1)
        if max(abs(g-t0-x*p))*1440<=5:out.append((n,t0,p))
    return out
def search(sectors):
    obs=[load(s) for s in sectors]
    rows=[]
    for n,t0,p in aliases():
        bins=np.arange(-24,25,2)
        scores=[]
        for t,a,*_ in obs:
            dt=(t-t0-np.rint((t-t0)/p)*p)*1440
            count=np.histogram(dt,np.arange(-29,30,2))[0]
            sums=np.histogram(dt,np.arange(-29,30,2),weights=-a)[0]
            box=lambda x:np.convolve(x,np.ones(5),'valid')
            scores.append(box(sums)/(np.sqrt(np.maximum(box(count),1))*a.std()))
        total=np.sum(scores,axis=0)/np.sqrt(len(obs))
        j=total.argmax()
        rows.append([n,t0,p,bins[j],total[j],*[s[j] for s in scores]])
    rows=sorted(rows,key=lambda r:-r[4])
    print(len(rows))
    for row in rows[:8]:print(np.round(row,8))
    np.savetxt('training.csv',rows,delimiter=',')

search([66,93])

n,t0,p,shift,*_=np.loadtxt('training.csv',delimiter=',')[0]
print(n,t0,p,shift)
def test(s):
    t,a,f,dist=load(s)
    for phase in (0,.5,1/3,2/3,.25,.75):
        q=(t-t0-shift/1440)/p-phase
        k=np.rint(q)
        dt=(q-k)*p*1440
        maps=[]; ns=[]
        for j in np.unique(k):
            core=(k==j)&(abs(dt)<=5)
            left=(k==j)&(dt>=-35)&(dt<-15)
            right=(k==j)&(dt<=35)&(dt>15)
            if min(core.sum(),left.sum(),right.sum())<2:continue
            maps.append((f[left].mean(0)+f[right].mean(0))/2-f[core].mean(0));ns.append(j)
        w=np.exp(-.5*(dist/.75)**2)
        maps=np.array(maps)
        val=maps@(w/w.sum())
        def stat(v):return (len(v),round(v.mean(),4),round(v.std(ddof=1)/np.sqrt(len(v)),4))
        sn=maps.mean(0)/maps.std(0,ddof=1)*np.sqrt(len(val))
        print(s,round(phase,3),stat(val),'peak',round(dist[sn.argmax()],2),round(dist[maps.mean(0).argmax()],2),round(sn.max(),2))
        if phase==0:
            print('parity',*[stat(val[np.array(ns)%2==i]) for i in [0,1]])
            print('positive',sum(val>0))
if __name__=='__main__':
    for s in [103,104,66,93]:test(s)

# Post-fit independent checks use the TESS-only linear clock below.

t0,p=60826.91881856152,.35170960401651874
for s in [39,66,93]:
 t,a,f,dist=read('592309',s,260.15699824138983,-54.71965664178468,int(s!=39))
 for phase in [0,.5]:
  q=(t-t0)/p-phase
  n=np.rint(q)
  dt=(q-n)*p*1440
  rows=[]
  for c in np.unique(n):
   masks=[(n==c)&m for m in [abs(dt)<5,(dt<-15)&(dt>-35),(dt>15)&(dt<35)]]
   if min(m.sum() for m in masks)<1:continue
   core,left,right=[f[m].mean(0) for m in masks]
   rows.append((left+right)/2-core)
  mat=np.array(rows)
  weights=np.exp(-.5*(dist/.75)**2)
  vals=mat@(weights/weights.sum())
  sn=mat.mean(0)*np.sqrt(len(vals))/mat.std(0,ddof=1)
  print(s,phase,len(vals),vals.mean(),vals.std(ddof=1)/np.sqrt(len(vals)),dist[sn.argmax()])

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
rng=np.random.default_rng(421)
stars={r['source_id'][:6]:(float(r['ra_deg']),float(r['dec_deg']),float(r['p_orb_day'] or 0),float(r['t0_mjd_tcb'] or 0)) for r in csv.DictReader(open('findings/code/gaia-dr4-5371240367570089728-southern-eclipsing-wd-binaries/catalog.csv'))}
stars['539832']=(173.8133271856385,-35.69444049100653,.1844975,57144.520892)
stars['592309']=(*stars['592309'][:2],.35171005312473935,57315.44993624489)
sectors={'592309':[66,93,103,104],'580593':[66,93,100,101,102,103],'537124':[64,90,99,100,101,111],'535692':[63,90,99,111],'539832':[63,90,100,101,111]}
def run(key):
    rng=np.random.default_rng(421)
    ra,dec,p,t0=stars[key]
    width={'592309':5,'580593':3,'537124':4,'535692':7,'539832':5}[key]
    estimates=[]; cycles=[]
    fig,axes=plt.subplots(len(sectors[key]),2,figsize=(8,1.8*len(sectors[key])),layout='constrained',width_ratios=[3,1])
    for ax,s in zip(axes,sectors[key]):
        t,a,f,dist=read(key,s,ra,dec)
        q=(t-t0)/p
        k=np.rint(q)
        u=(q-k)*p*1440
        grid=np.arange(-30,31,2)
        ax[0].plot(grid,[a[abs(u-x)<1].mean() for x in grid],'.-',color='#175881')
        ax[0].axvline(0,color='gray',ls=':')
        ax[0].set_ylabel(f'S{s}  e-/s')
        if a.std()<.05:
            print('LOW SCATTER',s)
            ax[1].axis('off')
            continue
        # Fit a symmetric box with a 200 s integration ramp. Profile a constant and amplitude.
        j=abs(u)<36
        times=np.arange(-25,25.01,.1)
        h=np.clip(.5+(width-np.abs(u[j,None]-times))/(200/60),0,1)
        ids,idx=np.unique(k[j],return_inverse=True)
        def group(x):
            sums=np.zeros((len(ids),x.shape[1]))
            np.add.at(sums,idx,x)
            return sums
        counts=np.bincount(idx)
        signals=np.bincount(idx,weights=a[j])
        w=np.vstack([np.ones(len(ids)),rng.multinomial(len(ids),np.full(len(ids),1/len(ids)),size=500)])
        den=(w@counts)[:,None]
        sh=w@group(h)
        norm=np.sqrt(np.maximum(w@group(h*h)-sh**2/den,1e-8))
        scores=((w@signals)[:,None]*sh/den-w@group(a[j,None]*h))/norm
        best=times[scores.argmax(axis=1)]
        center=best[0]
        estimates.append(best)
        cycles.append(np.mean(ids))
        # Maps and depths at this fitted center, compared with the opposite phase.
        for phase in [0,.5]:
            v=q-phase-center/1440/p
            n=np.rint(v)
            dt=(v-n)*p*1440
            rows=[]
            for c in np.unique(n):
                masks=[(n==c)&m for m in [abs(dt)<width,(dt<-13)&(dt>-29),(dt>13)&(dt<29)]]
                if min(m.sum() for m in masks)<1:continue
                core,left,right=[f[m].mean(0) for m in masks]
                rows.append((left+right)/2-core)
            mat=np.array(rows)
            weights=np.exp(-.5*(dist/.75)**2)
            vals=mat@(weights/weights.sum())
            sn=mat.mean(0)*np.sqrt(len(vals))/mat.std(0,ddof=1)
            print(key,s,phase,len(vals),'center,boot_sd,depth,se,raw,sn_dist',*[round(float(x),4) for x in [center,best[1:].std(),vals.mean(),vals.std(ddof=1)/np.sqrt(len(vals)),dist[mat.mean(0).argmax()],dist[sn.argmax()]]])
            if phase==0:
                ax[0].axvline(center,color='#bc5027')
                ax[1].imshow(sn.reshape(9,9),origin='lower',cmap='coolwarm',vmin=-abs(sn).max(),vmax=abs(sn).max())
                y,x=np.unravel_index(dist.argmin(),(9,9))
                ax[1].plot(x,y,'+',c='lime',ms=11)
    axes[0,0].set_title('Folded flux and fitted center')
    axes[0,1].set_title('Deficit / SE')
    axes[-1,0].set_xlabel('Minutes from reference prediction')
    fig.savefig(key+'.jpg',dpi=103,pil_kwargs={'quality':72})
    cycles=np.array(cycles)
    ref=round(cycles.mean())
    slope,intercept=np.polyfit(cycles-ref,np.array(estimates)/1440,1)
    periods=p+slope
    epochs=t0+p*ref+intercept
    print('LINEAR',key,ref,'period and epoch TCB',periods[0],epochs[0],'boot SD',periods[1:].std(),epochs[1:].std())
    print('residuals min',np.round(np.array(estimates)[:,0]-(slope[0]*(cycles-ref)+intercept[0])*1440,2))
    if key=='592309':print('Gaia residuals',((g-epochs[0]+periods[0]/2)%periods[0]-periods[0]/2)*1440)
if __name__=='__main__':
    for key in ['592309', '580593', '537124', '535692']:run(key)
