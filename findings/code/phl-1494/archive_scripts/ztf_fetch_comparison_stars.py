# Run from a folder with a sibling folder ../raw. Public SNAD ZTF light-curve mirror, no login, 4 requests at a time.
"""Fetch ZTF light curves of stars near the target from the SNAD mirror (cones < 60 arcsec; hex-ish grid), keep field 301 rcid 47 stars
with median raw mag within 1.3 mag of the target's, >=150 epochs. Saves compact parquet. 4 concurrent requests max."""
import numpy as np, pandas as pd, requests, time, sys
from concurrent.futures import ThreadPoolExecutor
ra0,dec0=48.950407,-16.755791
URL="https://db.ztf.snad.space/api/v3/data/latest/circle/full/json"
R_MAX=13.0 # arcmin
step=80.0/3600 # deg
pts=[]
n=int(R_MAX*60/80)+1
for i in range(-n,n+1):
    for j in range(-n,n+1):
        dx=i*step; dy=j*step
        if np.hypot(dx,dy)*60<=R_MAX+0.5:
            pts.append((ra0+dx/np.cos(np.radians(dec0)),dec0+dy))
print(len(pts),"cones",flush=True)
S=requests.Session(); S.headers["User-Agent"]="lc-check/1.0"
def get(p):
    for k in range(5):
        try:
            r=S.get(URL,params={"ra":f"{p[0]:.6f}","dec":f"{p[1]:.6f}","radius_arcsec":"59"},timeout=120)
            if r.status_code==200: return r.json()
        except Exception as e: pass
        time.sleep(2**k)
    return None
rows=[];meta={}
tmag={'zg':16.9,'zr':17.2,'zi':17.4}
with ThreadPoolExecutor(4) as ex:
    for ii,res in enumerate(ex.map(get,pts)):
        if res is None: print("fail",ii); continue
        for oid,v in res.items():
            m=v['meta']
            if m['fieldid']!=301 or m['rcid']!=47 or oid in meta: continue
            lc=v['lc']
            if len(lc)<(50 if m['filter']=='zi' else 150): continue
            mags=np.array([p['mag'] for p in lc])
            if abs(np.median(mags)-tmag[m['filter']])>1.3: continue
            meta[oid]=dict(oid=oid,filter=m['filter'],ra=m['coord']['ra'],dec=m['coord']['dec'],n=len(lc),med=float(np.median(mags)))
            for p in lc: rows.append((oid,p['mjd'],p['mag'],p['magerr'],p.get('clrcoeff',np.nan),p.get('catflags',0)))
        if ii%40==0: print(ii,len(meta),flush=True)
df=pd.DataFrame(rows,columns=['oid','mjd','mag','magerr','clrcoeff','catflags'])
df.to_parquet("../raw/comp_lc.parquet"); pd.DataFrame(meta.values()).to_parquet("../raw/comp_meta.parquet")
print(len(meta),len(df))
