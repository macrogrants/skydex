"""Rubin alert stamps -> 512x512 north-up, east-left WebP cutouts for the lead object, plus stamp statistics for both objects."""
import sys,os,pickle,json; import numpy as np,pandas as pd
from astropy.wcs import WCS
from astropy.time import Time
from scipy.ndimage import map_coordinates
from PIL import Image
from alerce.core import Alerce
ID='rubin-alerce-cap25a'; A=f'submission/skydex/findings/assets/{ID}'; os.makedirs(A,exist_ok=True); os.makedirs('data/stamps',exist_ok=True)
P=pd.read_pickle('data/skydex_prep.pkl'); D=pd.read_csv('data/skydex_det_full.csv'); BAND='ugrizy'; FOV=4.0   # largest north-up square fully inside a rotated 6 arcsec stamp is 6/sqrt(2) = 4.24 arcsec
def stamps(name,rows):
    f=f'data/stamps/{name}.pkl'; S=pickle.load(open(f,'rb')) if os.path.exists(f) else {}
    a=Alerce()
    for r in rows.itertuples():
        if int(r.measurement_id) not in S: S[int(r.measurement_id)]=a.get_stamps(int(r.oid),measurement_id=int(r.measurement_id),survey='lsst')
    pickle.dump(S,open(f,'wb')); return S
def north_up(hdu,ra,dec):
    w=WCS(hdu.header); n=512; half=FOV/2/3600
    x=np.linspace(half,-half,n)/np.cos(np.radians(dec)); y=np.linspace(half,-half,n)      # east left, north up
    RA,DE=np.meshgrid(ra+x,dec+y); px,py=w.all_world2pix(RA,DE,0)
    return map_coordinates(np.nan_to_num(hdu.data.astype(float)),[py,px],order=1,cval=np.nan)
def save(img,lo,hi,path):
    g=np.clip((np.nan_to_num(img,nan=lo)-lo)/(hi-lo),0,1); Image.fromarray((255*g).astype(np.uint8)).convert('RGB').save(path,'WEBP',quality=82,method=6)
stats={}
for name in P:
    d=P[name][0].merge(D[['oid','mjd','measurement_id']],on=['oid','mjd']).sort_values('mjd').reset_index(drop=True)
    S=stamps(name,d); rows=[]
    for r in d.itertuples():
        s=S[int(r.measurement_id)]; sc,te,di=(s[k].data.astype(float) for k in ('cutoutScience','cutoutTemplate','cutoutDifference'))
        edge=np.r_[te[:5].ravel(),te[-5:].ravel(),te[5:-5,:5].ravel(),te[5:-5,-5:].ravel()]; sig=np.nanstd(edge)
        ap=lambda im:float(np.nansum(im[12:18,12:18])-36*np.nanmedian(np.r_[im[:5].ravel(),im[-5:].ravel()]))
        rows.append(dict(measurement_id=int(r.measurement_id),utc=Time(r.utc,format='mjd').isot[:19],band=BAND[int(r.band)],sci_ap_nJy=round(ap(sc)),tmpl_ap_nJy=round(ap(te)),diff_ap_nJy=round(ap(di)),tmpl_ap_sigma=round(ap(te)/(6*sig),2),diff_ap_sigma=round(ap(di)/(6*np.nanstd(np.r_[di[:5].ravel(),di[-5:].ravel()])),1)))
    stats[name]=rows; print(name); print(pd.DataFrame(rows).to_string())
    if name=='CAP25A':
        frames=[]
        for nt,g in d.groupby('night'):
            r=g.iloc[0]; s=S[int(r.measurement_id)]; sci=north_up(s['cutoutScience'],r.ra,r.dec); tm=north_up(s['cutoutTemplate'],r.ra,r.dec)
            lo,hi=np.nanpercentile(sci,5),np.nanpercentile(sci,99.8)
            date=Time(r.utc,format='mjd').isot[:10]; b=BAND[int(r.band)]
            save(sci,lo,hi,f'{A}/sci_{date}_{b}.webp'); frames.append((f'findings/assets/{ID}/sci_{date}_{b}.webp',f'Rubin {b}-band science stamp · {date} UTC'))
            if not any('template' in f[0] for f in frames):
                save(tm,lo,hi,f'{A}/template_{date}_{b}.webp'); frames.append((f'findings/assets/{ID}/template_{date}_{b}.webp',f'Rubin {b}-band template at the same position and stretch (object absent)'))
        json.dump(frames,open('data/stamps/frames.json','w')); print(frames); print({f:os.path.getsize(os.path.join(A,f)) for f in os.listdir(A)})
json.dump(stats,open(f'submission/skydex/findings/code/{ID}/stamp_checks.json','w'),indent=1)
