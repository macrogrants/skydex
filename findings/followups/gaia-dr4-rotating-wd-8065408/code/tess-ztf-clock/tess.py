"""TESSCut follow-up for the SkyDex white dwarf candidate.
Run with Python, requests, NumPy, Astropy, Matplotlib. No source tree dependency.
"""
import argparse,datetime,hashlib,io,json,zipfile,csv
from pathlib import Path
import requests
import numpy as np
from astropy.io import fits
from astropy.wcs import WCS
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

# ICRS deg, frequency per day, BTJD minimum (arbitrary for incoherent band), sectors
STARS={'140762': (254.007206, 46.817831, 40.72997658, 980.781455, [51, 52, 53, 78, 79])}
# Matched windows separated by 0.06 c/d outside central +/-0.18 c/d.
OFFSETS=np.r_[0,np.arange(-103,-3),np.arange(4,104)]*.06

def load(cache,k,s):
    a,d,*_=STARS[k]
    url=f'https://mast.stsci.edu/tesscut/api/v0.1/astrocut?ra={a}&dec={d}&x=9&y=9&units=px&sector={s}'
    path=cache/f'{k}_s{s}.zip'
    meta=Path(str(path)+'.meta')
    if not path.exists():
        r=requests.get(url,timeout=100)
        r.raise_for_status()
        with zipfile.ZipFile(io.BytesIO(r.content)) as z:assert z.testzip() is None
        path.write_bytes(r.content)
        meta.write_text(json.dumps(dict(url=url,retrieved=datetime.datetime.now(datetime.timezone.utc).isoformat(),publisher='MAST TESSCut',access='public',sha256=hashlib.sha256(r.content).hexdigest()),indent=2))
    receipt=json.loads(meta.read_text())
    raw=path.read_bytes()
    assert receipt['url']==url and hashlib.sha256(raw).hexdigest()==receipt['sha256']
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        assert len(z.namelist())==1
        receipt['product']=z.namelist()[0]
        with fits.open(io.BytesIO(z.read(receipt['product']))) as hd:
            assert hd[1].header['BJDREFI']==2457000 and hd[1].header['TIMESYS']=='TDB'
            x,y=WCS(hd[2].header).world_to_pixel_values(a,d)
            data=hd[1].data
            f=data['FLUX'].astype(float).reshape(-1,81)
            use=(data['QUALITY']==0)&np.isfinite(data['TIME'])&np.isfinite(f).all(1)
            t=data['TIME'][use].astype(float)
            f=f[use]
    scene=np.median(f,axis=0)
    if np.ptp(scene)<=1:
        receipt['excluded_scene_range']=float(np.ptp(scene))
        print('Excluded low contrast',s,np.ptp(scene))
        return receipt
    f-=scene
    bg=np.median(f,axis=1)
    use=bg<np.percentile(bg,90)
    t=t[use]
    f=(f-bg[:,None])[use]
    cap=6*1.4826*np.median(abs(f),axis=0)
    f=np.clip(f,-cap,cap)
    Y,X=np.indices((9,9))
    dist=np.hypot(X-x,Y-y)
    w=np.exp(-.5*(dist.ravel()/.75)**2)
    return t,f,w/w.sum(),dist,float(x),float(y),scene,receipt

def detrend(t,f):
    blocks=[]
    for h in np.unique(np.floor(t*8)):
        m=np.floor(t*8)==h
        if m.sum()<(10 if np.median(np.diff(t))>.005 else 30): continue
        u=t[m]
        q=np.linalg.qr(np.column_stack([np.ones(len(u)),u-u.mean()]))[0]
        blocks.append((u,f[m]-q@(q.T@f[m]),q))
    return blocks

def trial(blocks,w,grid,t0):
    # Fourier coefficients of high-pass residuals, controls and prediction treated alike.
    t=np.concatenate([u for u,a,q in blocks])
    y=np.concatenate([a@w for u,a,q in blocks])
    return np.concatenate([-2/len(y)*np.exp(2j*np.pi*b[:,None]*(t-t0))@y for b in np.array_split(grid,32)])

def write(file,rows):
    with file.open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=rows[0])
        w.writeheader()
        w.writerows(rows)

def run(cache,out):
    cache.mkdir(exist_ok=True,parents=True)
    out.mkdir(exist_ok=True,parents=True)
    ledger=[]; scores=[]; controls=[]; combined=[]; checks=[]
    fig,axes=plt.subplots(4,3,figsize=(9,10),layout='constrained')
    rr=0
    for k,(ra,dec,f0,t0,sectors) in STARS.items():
        band=k=='495742'
        grid=f0+OFFSETS[:,None]+(np.linspace(-.010,.010,5) if band else np.array([0.]))
        stack=[]
        for s in sectors:
            result=load(cache,k,s)
            if isinstance(result,dict):
                ledger.append(result)
                continue
            t,f,w,dist,x,y,scene,receipt=result
            ledger.append(receipt)
            blocks=detrend(t,f)
            coef=trial(blocks,w,grid.ravel(),t0).reshape(grid.shape)
            j=np.argmax(abs(coef)**2,axis=1)
            value=coef[np.arange(len(coef)),j]
            freq=grid[0,j[0]]
            statistic=abs(value)**2 if band else value.real
            stack.append(statistic/np.median(abs(statistic[1:])))
            for df,z in zip(OFFSETS,value):
                controls.append(dict(target=k,sector=s,offset=df,cos=z.real,sin=z.imag))
            vectors=np.array([-2*np.exp(2j*np.pi*freq*(u-t0))@a for u,a,q in blocks])
            counts=np.array([len(u) for u,a,q in blocks])
            vector=vectors.sum(0)/counts.sum()
            residual=vectors-counts[:,None]*vector
            def err(v):return np.sqrt((v*v).sum(0)*len(v)/(len(v)-1))/counts.sum()
            raw=abs(vector) if band else vector.real
            sn=np.hypot(vector.real/err(residual.real),vector.imag/err(residual.imag)) if band else vector.real/err(residual.real)
            z=vector@w
            e=err((residual@w).real)
            row=dict(target=k,sector=s,n=counts.sum(),blocks=len(blocks),freq=freq,cos=z.real,se_cos=e,sin=z.imag,se_sin=err((residual@w).imag),amplitude=abs(z),phase=np.angle(z)/(2*np.pi),Nge200=int(np.sum(statistic[1:]>=statistic[0])),raw_px=dist.flat[raw.argmax()],sn_px=dist.flat[sn.argmax()],sn_max=sn.max(),x=x,y=y)
            print(k,s,*(round(row[key],4) for key in ('freq','cos','se_cos','sin','se_sin','Nge200','raw_px','sn_px','sn_max')),flush=True)
            scores.append(row)
            # Follow-up sensitivity checks at the selected central-aperture frequency.
            mid=len(blocks)//2
            for width in (.5,.75,1.0):
                weight=np.exp(-.5*(dist.ravel()/width)**2)
                weight/=weight.sum()
                for label,sel in [('all',slice(None)),('first',slice(None,mid)),('last',slice(mid,None))]:
                    u=vectors[sel]@weight
                    n=counts[sel]
                    coef_test=u.sum()/n.sum()
                    r=u-n*coef_test
                    factor=np.sqrt(len(r)/(len(r)-1))/n.sum()
                    checks.append(dict(target=k,sector=s,freq=freq,width=width,subset=label,
                        cos=coef_test.real,sin=coef_test.imag,se_cos=np.linalg.norm(r.real)*factor,
                        se_sin=np.linalg.norm(r.imag)*factor,amplitude=abs(coef_test),
                        projection=(coef_test*np.conj(z)/abs(z)).real if band else coef_test.real))

            a,b,c=axes[rr];rr+=1
            a.imshow(np.arcsinh((scene.reshape(9,9)-scene.min())/10),origin='lower')
            a.set_ylabel(f'{k}  S{s}')
            b.imshow(sn.reshape(9,9),origin='lower',cmap='magma',vmin=0,vmax=max(4,sn.max()))
            for ax in a,b:ax.plot(x,y,'+',c='lime')
            c.scatter(OFFSETS[1:],statistic[1:],s=4)
            c.plot(0,statistic[0],'r*',ms=9)
            c.set_xlabel('Offset (cycles/day)')
        total=np.mean(stack,axis=0)
        combined.append(dict(target=k,sectors=len(stack),statistic=total[0],Nge200=sum(total[1:]>=total[0])))
    for ax,title in zip(axes[0],['Median scene','Standardized signal','Nearby controls']):ax.set_title(title)
    fig.savefig(out/'wd-maps.png',dpi=120)
    write(out/'wd-scores.csv',scores)
    write(out/'wd-checks.csv',checks)
    write(out/'wd-controls.csv',controls)
    write(out/'wd-combined.csv',combined)
    (out/'wd-ledger.json').write_text(json.dumps(ledger,indent=2))
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--cache',type=Path,default=Path('wd-cache'))
    p.add_argument('--out',type=Path,default=Path('wd-140762'))
    args=p.parse_args()
    run(args.cache,args.out)
