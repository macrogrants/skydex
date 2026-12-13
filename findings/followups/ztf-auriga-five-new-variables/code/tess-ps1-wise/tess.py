from pathlib import Path
import requests, hashlib
def download(name,url):
    path=Path(name)
    if not path.exists():
        r=requests.get(url,timeout=150)
        r.raise_for_status()
        path.write_bytes(r.content)
    raw=path.read_bytes()
    print(name,hashlib.sha256(raw).hexdigest())
    return raw
import json,zlib,zipfile,io,hashlib,csv
import numpy as np
from astropy.io import fits
from astropy.wcs import WCS
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
rng=np.random.default_rng(103)
out=[]
stars=[(float(r['ra_deg']),float(r['dec_deg']),float(r['P_d']),float(r['T0_HMJD_min'])-56999.5+69.184/86400) for r in csv.DictReader(open('findings/code/ztf-auriga-five-new-variables/catalog.csv'))]
urls={
    "a1s59": "https://mast.stsci.edu/tesscut/api/v0.1/astrocut?ra=81.431969&dec=49.918133&x=9&y=9&units=px&sector=59",
    "a1s86": "https://mast.stsci.edu/tesscut/api/v0.1/astrocut?ra=81.431969&dec=49.918133&x=9&y=9&units=px&sector=86",
    "a2s59": "https://mast.stsci.edu/tesscut/api/v0.1/astrocut?ra=82.32692&dec=49.411167&x=9&y=9&units=px&sector=59",
    "a2s86": "https://mast.stsci.edu/tesscut/api/v0.1/astrocut?ra=82.32692&dec=49.411167&x=9&y=9&units=px&sector=86",
    "a3s59": "https://mast.stsci.edu/tesscut/api/v0.1/astrocut?ra=81.027252&dec=50.079041&x=9&y=9&units=px&sector=59",
    "a3s86": "https://mast.stsci.edu/tesscut/api/v0.1/astrocut?ra=81.027252&dec=50.079041&x=9&y=9&units=px&sector=86",
    "a4s59": "https://mast.stsci.edu/tesscut/api/v0.1/astrocut?ra=81.233284&dec=50.430714&x=9&y=9&units=px&sector=59",
    "a4s86": "https://mast.stsci.edu/tesscut/api/v0.1/astrocut?ra=81.233284&dec=50.430714&x=9&y=9&units=px&sector=86",
    "a5s59": "https://mast.stsci.edu/tesscut/api/v0.1/astrocut?ra=80.821602&dec=49.310955&x=9&y=9&units=px&sector=59",
    "a5s86": "https://mast.stsci.edu/tesscut/api/v0.1/astrocut?ra=80.821602&dec=49.310955&x=9&y=9&units=px&sector=86"
}
fig,axes=plt.subplots(len(urls),4,figsize=(11,2.45*len(urls)),layout='constrained',squeeze=False)
for ax,(key,url) in zip(axes,urls.items()):
    i=int(key[1])
    ra,dec,P,T=stars[(i-1)%len(stars)]
    raw=download(key+'.zip',url)
    z=zipfile.ZipFile(io.BytesIO(raw))
    with fits.open(io.BytesIO(z.read(z.namelist()[0]))) as h:
        d=h[1].data
        assert h[1].header['BJDREFI']==2457000 and h[1].header['TIMESYS']=='TDB'
        x,y=WCS(h[2].header).world_to_pixel_values(ra,dec)
        f=d['FLUX'].reshape(-1,81).astype(float)
        ok=(d['QUALITY']==0)&np.isfinite(d['TIME'])&np.isfinite(f).all(axis=1)
        t=d['TIME'][ok].astype(float)
        f=f[ok]
    scene=np.median(f,axis=0)
    f-=scene
    bg=np.median(f,axis=1)
    f-=bg[:,None]
    use=bg<np.percentile(bg,90)
    t,f=t[use],f[use]
    sig=1.4826*np.median(abs(f),axis=0)
    f=np.clip(f,-5*sig,5*sig)
    Y,X=np.indices((9,9))
    dist=np.hypot(X-x,Y-y)
    w=np.exp(-.5*(dist/.75)**2).ravel()
    w/=w.sum()
    assert h[1].header['SECTOR']==int(key[3:])
    ph=(t-T)/P
    flux=f@w
    bins=np.arange(41)/40-.25
    b=(ph+.25)%1-.25
    vals=np.array([flux[(b>=a)&(b<c)].mean() if ((b>=a)&(b<c)).any() else np.nan for a,c in zip(bins,bins[1:])])
    ax[0].plot(bins[:-1]+.0125,vals,'.-')
    ax[0].set_ylabel(key+'  e-/s')
    ax[0].axvline(0,c='gray',ls=':')
    ax[0].axvline(.5,c='gray',ls=':')
    ax[1].imshow(np.arcsinh((scene.reshape(9,9)-scene.min())/10),origin='lower')
    width={1:.04,2:.06,3:.1,4:.08,5:.08,6:.015}[i]
    def diffs(p,center):
        cy=np.rint(p-center)
        dp=abs(p-center-cy)
        core=dp<width
        outer=(dp>max(width*1.5,.06))&(dp<max(width*1.5,.06)+max(.07,width))
        res=[]
        for n in np.unique(cy):
            a=core&(cy==n)
            l=outer&(cy==n)&(p<center+n)
            r=outer&(cy==n)&(p>center+n)
            if min(a.sum(),l.sum(),r.sum())>=3:
                res.append(.5*(f[l].mean(0)+f[r].mean(0))-f[a].mean(0))
        return np.array(res).reshape(-1,81)
    row=dict(key=key,n=len(t),x=float(x),y=float(y),period=P)
    for col,cen in enumerate([0,.5,.25,.75]):
        mat=diffs(ph,cen)
        if len(mat)<2:continue
        image=mat.mean(0).reshape(9,9)
        a=mat@w
        row[f'd{col}']=a.mean()
        row[f'se{col}']=a.std(ddof=1)/np.sqrt(len(a))
        row[f'N{col}']=len(a)
        row[f'peakdist{col}']=dist.flat[image.argmax()]
        sn=(mat.mean(0)*np.sqrt(len(mat))/mat.std(0,ddof=1)).reshape(9,9)
        row[f'snpeakdist{col}']=dist.flat[sn.argmax()]
        row[f'snpeak{col}']=sn.max()
        if col<2:
            image=sn
            lim=np.max(abs(image))
            ax[col+2].imshow(image,cmap='coolwarm',vmin=-lim,vmax=lim,origin='lower')
    for q in ax[1:]:
        if q.images:q.plot(x,y,'+',c='lime',ms=11)
        else:q.axis('off')
    # Adjacent half-cycle depths relative to their respective local baselines
    paired_local=[]
    for k in np.unique(np.floor(ph+.25)):
        h=[]
        for center in [k,k+.5]:
            dp=ph-center
            a=max(width*1.5,.06)
            end=a+max(.07,width)
            masks=[abs(dp)<width,(dp>a)&(dp<end),(dp<-a)&(dp>-end)]
            if min(m.sum() for m in masks)<3:break
            dip,right,left=[flux[m].mean() for m in masks]
            h.append(.5*(right+left)-dip)
        if len(h)==2:paired_local.append(h[0]-h[1])
    if len(paired_local)>2:
        row['localdiff']=np.mean(paired_local)
        row['localerr']=np.std(paired_local,ddof=1)/np.sqrt(len(paired_local))
    # Compare opposite minima within the same complete orbit, no sideband subtraction.
    v=[]
    for n in np.unique(np.floor(ph+.25)):
        a=abs(ph-n)<width
        c=abs(ph-n-.5)<width
        if min(a.sum(),c.sum())>=4:v.append(flux[c].mean()-flux[a].mean())
    if len(v)>=3:
        v=np.array(v)
        row['paired']=v.mean()
        row['paired_se']=v.std(ddof=1)/np.sqrt(len(v))
        row['pair_n']=len(v)
        row['sign_flips_ge_of_10000']=int(np.sum(abs(rng.choice([-1,1],(10000,len(v)))@v)>=abs(v.sum())-1e-9))
    print(key,[(k,round(float(a),2)) for k,a in row.items() if k in ('d0','se0','d1','se1','peakdist0','peakdist1','paired','paired_se','sign_flips_ge_of_10000')],flush=True)
    out.append(row)
for q,title in zip(axes[0],['ZTF phase','Median scene','Primary deficit / SE','Half-cycle deficit / SE']):q.set_title(title)
with open('scores.csv','w',newline='') as file:
    writer=csv.DictWriter(file,fieldnames=out[0])
    writer.writeheader()
    writer.writerows(out)
fig.savefig('maps.jpg',dpi=100,pil_kwargs={'quality':73})
from matplotlib.transforms import Bbox
fig.savefig('eclipsers.jpg',dpi=100,bbox_inches=Bbox.from_bounds(0,14.51,11,9.99),pil_kwargs={'quality':65})
