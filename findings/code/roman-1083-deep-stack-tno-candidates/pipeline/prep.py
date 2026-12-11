#!/usr/bin/env python
"""Stage 1: stream pass-01 L2 cal frames for one detector, convert to uJy/pix, mask bad dq,
subtract a coarse sky, bin 2x2, save float32 flux + variance to /var/tmp/roman-deep/<det>/bin/.
Deletes each downloaded raw file after binning (uses Orbit Lab's local copy read-only if present).
usage: prep.py wfi05"""
import sys, os, subprocess, time, numpy as np, pandas as pd, asdf
from scipy.ndimage import median_filter, zoom
det=sys.argv[1]
B='s3://stpubdata/roman/public/1083/L2/'
AWS='/var/tmp/roman-s3-big/venv/bin/aws'
OL='/var/tmp/roman-s3-big/data/L2cal/'
W=f'/var/tmp/roman-deep/{det}'; os.makedirs(W+'/bin',exist_ok=True); os.makedirs(W+'/raw',exist_ok=True); os.makedirs(W+'/wcs',exist_ok=True)
E=pd.read_csv(f'/workspace/roman-s3/products/epochs_{det}.csv')
rows=[]
for k,r in E.iterrows():
    cal=r.file.replace('_cat.parquet','_cal.asdf'); wcsf=r.file.replace('_cat.parquet','_wcs.asdf')
    out=f'{W}/bin/e{k:03d}.npz'
    if not os.path.exists(f'{W}/wcs/{wcsf}'):
        subprocess.run([AWS,'s3','cp','--no-sign-request',B+wcsf,f'{W}/wcs/{wcsf}','--only-show-errors'])
    if os.path.exists(out): continue
    src=OL+cal; tmp=None
    if not os.path.exists(src):
        tmp=f'{W}/raw/{cal}'
        for a in range(3):
            p=subprocess.run([AWS,'s3','cp','--no-sign-request',B+cal,tmp,'--only-show-errors'])
            if p.returncode==0 and os.path.getsize(tmp)>1e8: break
            time.sleep(5)
        src=tmp
    af=asdf.open(src,lazy_load=True,memmap=False); rm=af['roman']
    ph=rm['meta']['photometry']; conv=float(ph['conversion_megajanskys'])*1e12*float(ph['pixel_area'])  # DN/s -> uJy/pix
    d=np.asarray(rm['data']).astype(np.float32)*conv
    v=np.asarray(rm['err']).astype(np.float32)**2*conv**2
    dq=np.asarray(rm['dq']); bad=((dq&(1|2|32))>0) | ~np.isfinite(d) | ~np.isfinite(v) | (v<=0)
    t0=str(rm['meta']['exposure']['start_time']); t1=str(rm['meta']['exposure']['end_time'])
    af.close()
    if tmp: os.remove(tmp)
    d[bad]=np.nan
    # coarse sky: median in 64x64 blocks, median-filtered, upsampled
    n=4088; bs=56; nb=n//bs
    blk=d[:nb*bs,:nb*bs].reshape(nb,bs,nb,bs).transpose(0,2,1,3).reshape(nb,nb,-1)
    sky=np.nanmedian(blk,axis=2); sky=np.where(np.isfinite(sky),sky,np.nanmedian(sky)); sky=median_filter(sky,5,mode='nearest')
    skyf=zoom(sky,n/nb/1.0,order=1)[:n,:n]
    d=d-skyf
    good=np.isfinite(d)
    d0=np.where(good,d,0); v0=np.where(good,v,0)
    def b2(a): return a.reshape(2044,2,2044,2).sum(axis=(1,3))
    ng=b2(good.astype(np.float32)); fs=b2(d0); vs=b2(v0)
    ok=ng>=3; sc=np.where(ok,4/np.maximum(ng,1),0)
    F=np.where(ok,fs*sc,np.nan).astype(np.float32); V=np.where(ok,vs*sc*sc,np.nan).astype(np.float32)
    np.savez(out+'.tmp.npz',F=F,V=V); os.replace(out+'.tmp.npz',out)
    pd.DataFrame([dict(epoch=k,file=cal,filter=r['filter'],mjd_utc_mid=r.mjd_utc_mid,conv=conv,sky=float(np.nanmedian(skyf)),t0=t0,t1=t1)]).to_csv(out.replace('.npz','.csv'),index=False)
    print(k,cal,'%.1fs'%(time.time()),flush=True)
import glob
pd.concat([pd.read_csv(f) for f in sorted(glob.glob(W+'/bin/e*.csv'))]).to_csv(W+'/frames.csv',index=False)
open(f'{W}/PREPDONE','w').write('ok')
print('PREPDONE')
