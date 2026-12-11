import pandas as pd, requests, os, time
from concurrent.futures import ThreadPoolExecutor
s=pd.read_csv('selected.csv')
S=requests.Session(); S.headers['User-Agent']='ztf-cutout-check/0.1'
def job(r):
    f=str(r.filefracday); y,md,fr=f[:4],f[4:8],f[8:]
    u=f"https://irsa.ipac.caltech.edu/ibe/data/ztf/products/sci/{y}/{md}/{fr}/{r.fn}?center=48.950407,-16.755791&size=600arcsec&gzip=false"
    p='cut/'+r.fn
    if os.path.exists(p) and os.path.getsize(p)>10000: return 1
    for k in range(6):
        try:
            x=S.get(u,timeout=180)
            if x.status_code==200: open(p,'wb').write(x.content); return 1
        except Exception as e: pass
        time.sleep(5*(k+1))
    print('fail',r.fn); return 0
with ThreadPoolExecutor(2) as ex: print(sum(ex.map(job,[r for r in s.itertuples()])))
