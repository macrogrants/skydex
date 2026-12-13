"""Run in an empty output directory with Python, NumPy, Astropy and Matplotlib."""
import csv, json, hashlib
from pathlib import Path
import numpy as np
from astropy.io import fits
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

# Published full-baseline BTJD, period in d, duration in min, nominal peak ppt
stars={24978854:(3571.8878,4.3169659,120.6,22.3)}
shifts=np.arange(-45,45.01,.5)
def profile(x):
    return np.clip((D/2-abs(x))/(D*.18),0.,1.)

def fit(center,degree=1,inject=None):
    lo,hi=np.searchsorted(t,[center-5/24,center+5/24])
    x=(t[lo:hi]-center)*1440
    y=flux[lo:hi].copy()
    if not y.size: return
    good=np.isfinite(y)
    x,y=x[good],y[good]
    if len(x)<150: return
    if inject is not None:
        y-=amp*profile(x-inject)
    y-=np.median(y)
    good=abs(y)<6*1.4826*np.median(abs(y))
    x,y=x[good],y[good]
    if min(np.histogram(x,[-300,-120,-D/2,0,D/2,120,300])[0][[0,2,3,5]]/[42,14,14,42])<1: return
    q=np.linalg.qr(np.vander(x/300,degree+1))[0]
    templates=profile(x[:,None]-shifts)
    templates-=q@(q.T@templates)
    weights=np.sqrt((templates**2).sum(axis=0))

    scores=y[None,:]@templates/(-weights)
    idx=scores.argmax(axis=1)
    j=idx[0]
    depth=scores[0,j]/weights[j]
    detrended=y-q@(q.T@(y+depth*profile(x-shifts[j])))
    return shifts[idx],depth,x,detrended

def write(filename,rows):
    with open(filename,"w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=rows[0])
        w.writeheader()
        w.writerows(rows)

boot=[]; rng=np.random.default_rng(87)
events=[];controls=[];stats=[]
fig,axs=plt.subplots(1,3,figsize=(12,3.6),layout='constrained')
from urllib.request import urlopen
file = Path('hlsp_qlp_tess_ffi_s0097-0000000024978854_tess_v01_llc.fits')
if not file.exists():
    with urlopen('https://archive.stsci.edu/hlsps/qlp/s0097/0000/0000/2497/8854/hlsp_qlp_tess_ffi_s0097-0000000024978854_tess_v01_llc.fits', timeout=90) as response:
        file.write_bytes(response.read())
if hashlib.sha256(file.read_bytes()).hexdigest() != 'ffb58d66fbdd146ce1d515be97ad23cfdec728282e34ea281c3bf90638d1a572':
    raise ValueError('Unexpected QLP file hash')
with fits.open(file) as hd:
    tic=hd[0].header['TICID']; sector=hd[0].header['SECTOR']
    assert hd[1].header['BJDREFI']==2457000 and hd[1].header['TIMESYS']=='TDB'
    data=hd[1].data
    mask=(data['QUALITY']==0)&np.isfinite(data['TIME'])
    t=data['TIME'][mask]
    assert np.all(np.diff(t)>0)
    t0,P,D,amp=stars[tic]
    for product,degree in [('DET_FLUX',1),('SAP_FLUX',1),('DET_FLUX_SML',1),('DET_FLUX_LAG',1),('DET_FLUX',2)]:
        flux=1000*(data[product][mask].astype(float)-1)
        tag=dict(tic=tic,sector=sector,flux=product,degree=degree)
        obs=[]
        for n in np.unique(np.rint((t-t0)/P).astype(int)):
            center=t0+n*P
            res=fit(center,degree)
            if res is None: continue
            s,dep,x,y=res
            obs.append(s[0])
            if degree==1 and product=='DET_FLUX':
                residual=y+dep*profile(x-s[0])
                # Randomize the location of contiguous residual blocks, preserving local noise.
                m=len(x)
                ix=(rng.integers(0,m,(10000,(m+5)//6,1))+np.arange(6))%m
                sim=residual[ix.reshape(10000,-1)[:,:m]]-dep*profile(x)
                q=np.linalg.qr(np.vander(x/300,2))[0]
                shapes=profile(x[:,None]-shifts)
                shapes-=q@(q.T@shapes)
                recovered=shifts[(-sim@(shapes/np.linalg.norm(shapes,axis=0))).argmax(axis=1)]
                nominal=shifts[(-(sim+(dep-amp)*profile(x))@(shapes/np.linalg.norm(shapes,axis=0))).argmax(axis=1)]
                bg=data['SAP_BKG'][mask][abs(t-center)<5/24]
                boot.append(dict(**tag,cycle=n,bkg_median=round(float(np.nanmedian(bg)),2),nominal_abs_ge_obs_of_10000=int(sum(abs(nominal)>=abs(s[0]))),residual_rms_ppt=round(np.mean(residual**2)**.5,2),median_abs_min=np.median(abs(recovered)),p90_abs_min=round(np.percentile(abs(recovered),90),2),abs_ge_obs_of_10000=int(sum(abs(recovered)>=abs(s[0])))))
            events.append(dict(**tag,cycle=n,expected_btjd=round(center,7),offset_min=s[0],depth_ppt=round(dep,2)))
            if n==87 and degree==1 and product in ('DET_FLUX','SAP_FLUX'):
                ax=axs[int(product=='SAP_FLUX')]
                ax.scatter(x,y,s=6,color='steelblue')
                grid=np.arange(-180,181)
                ax.plot(grid,-dep*profile(grid-s[0]),color='darkorange')
                ax.axvline(0,ls=':',color='k')
                ax.set(xlabel='Minutes from prediction',ylabel='Relative flux (ppt)',title=f'Cycle 87   {product}   {s[0]:+.1f} min',xlim=(-180,180))
        null=[]
        for c in np.arange(t.min()+5/24,t.max()-5/24,10/24):
            if abs((c-t0+.5*P)%P-.5*P)<7/24: continue
            r0=fit(c,degree,0)
            r12=fit(c,degree,12)
            if r0 is None or r12 is None: continue
            a,b=r0[0][0],r12[0][0]
            controls.append(dict(**tag,btjd=round(c,7),recovered_zero_min=a,recovered_plus12_min=b))
            null.append([a,b])
        a,b=np.array(null).T
        stats.append(dict(**tag,N=len(obs),median_min=np.median(obs),control_count=len(a),median_abs_min=np.median(abs(a)),p90_abs_min=round(np.percentile(abs(a),90),2),abs_ge12=int(sum(abs(a)>=12)),plus12_within5=int(sum(abs(b-12)<=5))))
        if sector==97 and degree==1 and product=='DET_FLUX':
            ax=axs[2]
            ax.hist(a,bins=np.arange(-46,49,4),color='steelblue')
            ax.axvline(next(z['offset_min'] for z in events if z['cycle']==87),color='darkorange',label='Cycle 87')
            ax.legend()
            ax.set(title='Zero-offset injections, S97',xlabel='Recovered offset (min)',ylabel='Windows')
write('local.csv',boot)
write('events.csv',events);write('controls.csv',controls);write('summary.csv',stats)
fig.suptitle('TIC 24978854   /   TESS QLP sector 97   /   fixed-duration timing test')
fig.savefig('cycle87.png',dpi=115)
