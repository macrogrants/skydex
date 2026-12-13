"""J211151 TESS alias comparison. Python 3, NumPy, Astropy, Matplotlib, requests.
Run from any directory. Pass --cache PATH and --out PATH for explicit locations.
"""
from pathlib import Path
import argparse, datetime, hashlib, io, json, zipfile, csv
import numpy as np
from astropy.io import fits
from astropy.wcs import WCS
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import requests

RA,DEC=317.96268,32.73569
PERIODS=(0.1441422,0.1684971)
T0=58218.5966

def read(folder,s):
    path=folder/f'211151_s{s}.zip'
    url=f'https://mast.stsci.edu/tesscut/api/v0.1/astrocut?ra={RA}&dec={DEC}&x=9&y=9&units=px&sector={s}'
    meta=Path(str(path)+'.meta')
    if not path.exists():
        r=requests.get(url,timeout=100)
        r.raise_for_status()
        with zipfile.ZipFile(io.BytesIO(r.content)) as z:
            assert z.testzip() is None
        path.write_bytes(r.content)
        meta.write_text(json.dumps(dict(url=url,publisher='MAST TESSCut',access='public',
                    retrieved=datetime.datetime.now(datetime.timezone.utc).isoformat(),
                    sha256=hashlib.sha256(r.content).hexdigest()),indent=2))
    raw=path.read_bytes()
    receipt=json.loads(meta.read_text())
    assert hashlib.sha256(raw).hexdigest()==receipt['sha256'] and receipt['url']==url
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        assert len(z.namelist())==1
        receipt['product']=z.namelist()[0]
        with fits.open(io.BytesIO(z.read(receipt['product']))) as hd:
            h=hd[1].header
            assert h['BJDREFI']==2457000 and h['TIMESYS']=='TDB'
            x,y=WCS(hd[2].header).world_to_pixel_values(RA,DEC)
            d=hd[1].data
            a=d['FLUX'].astype(float).reshape(-1,81)
            m=(d['QUALITY']==0)&np.isfinite(d['TIME'])&np.isfinite(a).all(1)
            t=d['TIME'][m].astype(float)+56999.5
            a=a[m]
    scene=np.median(a,axis=0)
    a-=scene
    bg=np.median(a,axis=1)
    m=bg<np.percentile(bg,90)
    a=(a-bg[:,None])[m]
    sig=1.4826*np.median(abs(a),axis=0)
    a=np.clip(a,-6*sig,6*sig)
    Y,X=np.indices((9,9))
    dist=np.hypot(X-x,Y-y)
    w=np.exp(-.5*(dist/.75)**2).ravel()
    receipt.update(median_scene_min=float(scene.min()),median_scene_max=float(scene.max()),n=len(a))
    return t[m],a,w/w.sum(),x,y,dist,scene,receipt

def waves(t,a,p):
    u=(t-T0)/p
    out=[]
    for n in np.unique(np.rint(u)):
        m=abs(u-n)<.5
        v=u[m]-n
        if len(v)<10 or np.ptp(v)<.8:continue
        X=np.column_stack([np.ones_like(v),v,-np.cos(2*np.pi*v),-np.sin(2*np.pi*v)])
        out.append(np.linalg.lstsq(X,a[m],rcond=None)[0][2:])
    return np.array(out)

def main(cache,out):
    for folder in (cache,out):folder.mkdir(parents=True,exist_ok=True)
    rows=[]; ledger=[]; train={}
    rng=np.random.default_rng(211151)
    fig,axes=plt.subplots(3,3,figsize=(9,8),layout='constrained')
    for s,ax in zip((55,56,82),axes):
        t,a,w,x,y,d,scene,receipt=read(cache,s)
        ledger.append(receipt)
        ax[0].imshow(scene.reshape(9,9),origin='lower')
        ax[0].set_ylabel(f'Sector {s}')
        ax[0].plot(x,y,'+',color='red')
        if np.ptp(scene)<1:
            receipt['status']='excluded after inspection, median scene range under 1 e-/s'
            for q in ax[1:]:q.axis('off')
            ax[1].text(.15,.5,'Scene lacks contrast')
            continue
        receipt['status']='analyzed'
        for q,p in zip(ax[1:],PERIODS):
            b=waves(t,a,p)
            c=b@w
            mu=c.mean(0)
            se=c.std(0,ddof=1)/np.sqrt(len(c))
            if s==55: train[p]=mu/np.linalg.norm(mu)
            proj=c@train[p]
            signs=rng.choice([-1,1],(10000,len(proj)))
            ge=int(np.sum(abs(signs@proj)>=abs(proj.sum())-1e-10))
            raw=np.linalg.norm(b.mean(0),axis=0)
            score=np.linalg.norm(b.mean(0)/b.std(0,ddof=1),axis=0)*np.sqrt(len(b))
            q.imshow(score.reshape(9,9),origin='lower',vmin=0,vmax=6,cmap='magma')
            q.plot(x,y,'+',color='lime')
            rows.append(dict(sector=s,period=p,cycles=len(c),cos=mu[0],sin=mu[1],
                     se_cos=se[0],se_sin=se[1],semiamp=np.linalg.norm(mu),
                     phase_min=np.arctan2(mu[1],mu[0])/(2*np.pi),projection=proj.mean(),
                     projection_se=proj.std(ddof=1)/np.sqrt(len(c)),flip_ge_10000=ge,
                     peak_raw_px=d.flat[raw.argmax()],peak_standardized_px=d.flat[score.argmax()],
                     peak_standardized=score.max()))
    for q,title in zip(axes[0],['Median pixel flux',*map(lambda p:f'{p} d',PERIODS)]):q.set_title(title)
    fig.suptitle('J211151   /   TESS   /   standardized harmonic amplitude')
    fig.savefig(out/'j211151.png',dpi=120)
    with (out/'j211151.csv').open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=rows[0])
        writer.writeheader()
        writer.writerows(rows)
    (out/'j211151.json').write_text(json.dumps(ledger,indent=2))
if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--cache',type=Path,default=Path('tess-cache'))
    parser.add_argument('--out',type=Path,default=Path('tess-results'))
    args=parser.parse_args()
    main(args.cache,args.out)
