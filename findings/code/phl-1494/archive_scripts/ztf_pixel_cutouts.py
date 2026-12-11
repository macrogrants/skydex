# Selects the exposures (field 301, infobits 0, seeing < 3.2 arcsec; 2024-08-01..2025-02-28 and 2025-08-13..2025-10-20; the 10 best-seeing per band per season) from meta.csv,
# the IRSA ZTF science-image metadata table for the position (fetched from the IRSA ZTF image service, no login), and downloads 10-arcmin cutouts. Cutouts are not kept.
import pandas as pd, requests, os
d=pd.read_csv('meta.csv'); d['date']=d.obsdate.str[:10]
d=d[(d.field==301)&(d.infobits==0)&d.filtercode.isin(['zg','zr'])&(d.seeing<3.2)]
A=d[(d.date>='2024-08-01')&(d.date<='2025-02-28')].assign(season='2024')
B=d[(d.date>='2025-08-13')&(d.date<='2025-10-20')].assign(season='2025')
s=pd.concat([A,B]).sort_values('seeing').groupby(['season','filtercode']).head(10)
s.to_csv('selected.csv',index=False)
S=requests.Session(); S.headers['User-Agent']='ztf-cutout-check/0.1'
from concurrent.futures import ThreadPoolExecutor
ok=[]
def job(r):
    f=str(r.filefracday); y,md,fr=f[:4],f[4:8],f[8:]
    fn=f"ztf_{f}_{r.field:06d}_{r.filtercode}_c{r.ccdid:02d}_o_q{r.qid}_sciimg.fits"
    u=f"https://irsa.ipac.caltech.edu/ibe/data/ztf/products/sci/{y}/{md}/{fr}/{fn}?center=48.950407,-16.755791&size=600arcsec&gzip=false"
    p='cut/'+fn
    if not os.path.exists(p):
        import time
        for k in range(5):
            x=S.get(u,timeout=180)
            if x.status_code==200: break
            time.sleep(5*(k+1))
        if x.status_code!=200: print('fail',fn,x.status_code); return None
        open(p,'wb').write(x.content)
    return fn
with ThreadPoolExecutor(2) as ex: ok=[x for x in ex.map(job,[r for _,r in s.iterrows()]) if x]
print(len(ok))
