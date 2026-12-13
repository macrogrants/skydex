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
download('ref0.csv','https://irsa.ipac.caltech.edu/cgi-bin/ZTF/nph_light_curves?POS=CIRCLE+276.428415+12.062845+0.00036&FORMAT=CSV&BAD_CATFLAGS_MASK=32768')
download('ref1.csv','https://irsa.ipac.caltech.edu/cgi-bin/ZTF/nph_light_curves?POS=CIRCLE+276.420529+12.063682+0.00036&FORMAT=CSV&BAD_CATFLAGS_MASK=32768')
download('ref2.csv','https://irsa.ipac.caltech.edu/cgi-bin/ZTF/nph_light_curves?POS=CIRCLE+276.426094+12.065719+0.00036&FORMAT=CSV&BAD_CATFLAGS_MASK=32768')
download('ref3.csv','https://irsa.ipac.caltech.edu/cgi-bin/ZTF/nph_light_curves?POS=CIRCLE+276.434546+12.049094+0.00036&FORMAT=CSV&BAD_CATFLAGS_MASK=32768')
download('ref4.csv','https://irsa.ipac.caltech.edu/cgi-bin/ZTF/nph_light_curves?POS=CIRCLE+276.427862+12.043606+0.00036&FORMAT=CSV&BAD_CATFLAGS_MASK=32768')
from pathlib import Path
import numpy as np
import pandas as pd
import hashlib
root=Path('.')
src=root/'findings/code'
oph=src/'ztf-oph-j182542-eclipsing-hot-subdwarf-candidate'

def read(path):
    print(path.name,hashlib.sha256(path.read_bytes()).hexdigest())
    a=pd.read_csv(path)
    return a[(a.catflags==0)&(a.magerr>0)&(a.magerr<.25)].copy()
def year(t):
    return pd.to_datetime(t+2400000.5,unit='D',origin='julian').year.to_numpy()
def design(t,h):
    z=2*np.pi*t[:,None]*h
    return np.column_stack([np.ones(len(t)),np.cos(z),np.sin(z)])
def fit(x,y):
    w=np.ones(len(y))
    for _ in range(6):
        p=np.linalg.lstsq(x*w[:,None],y*w,rcond=None)[0]
        r=abs(y-x@p)
        w=np.sqrt(np.minimum(1,2*np.median(r)/np.maximum(r,1e-10)))
    return p
a=read(oph/'lightcurve.csv').reset_index(drop=True)
assert len(a)==1599
refs=[]
for i in range(5):
    q=read(root/f'ref{i}.csv')
    print(i,q.groupby('filtercode').mag.agg(['count','median']))
    q['shift']=q.mag-q.groupby('oid').mag.transform('median')
    refs.append(q.groupby('expid')['shift'].median())
R=pd.concat(refs,axis=1).reindex(a.expid)
a['ref']=R.median(axis=1).where(R.count(axis=1)>=3).to_numpy()
rng=np.random.default_rng(321)
def compare(ph,y,night,center=.5,width=.015,bootstrap=False):
    d=abs(ph-center)
    def values(mask):
        return pd.Series(y[mask]).groupby(night[mask]).median().to_numpy()
    c=values(d<=width)
    s=values((d>.03)&(d<=.10))
    est=np.median(c)-np.median(s)
    if bootstrap:
        def boot(z):
            return np.median(rng.choice(z,(10000,len(z))),axis=1)
        print('nights core/flank',len(c),len(s),'median diff, 95% bootstrap',round(est,2),np.round(np.percentile(boot(c)-boot(s),[2.5,97.5]),2))
    return est
centers=np.r_[np.arange(15,39),np.arange(62,86)]/100
for band,g in a.groupby('filtercode'):
    g=g.dropna(subset=['ref'])
    ph=((g.bmjd_tdb.to_numpy()-59600.012638)/.64341213)%1
    t=g.mjd.to_numpy()
    night=t.astype(int)
    yr=year(t)
    m=g.mag.to_numpy()*1000
    ref=g.ref.to_numpy()*1000
    print(band,len(t),'core',np.sum(abs(ph-.5)<=.015))
    for label,y in [('raw',m),('control',ref),('corrected',m-ref)]:
        print(label)
        x=design(ph,[1,2])
        ok=(abs(ph-.5)>.03)&(abs(ph-.5)<.45)
        r=y-x@fit(x[ok],y[ok])
        obs=compare(ph,r,night,bootstrap=True)
        print('without harmonic removal',round(compare(ph,y,night),2))
        if label!='corrected':continue
        for i in range(5):
            other=R.iloc[g.index].iloc[:,np.arange(5)!=i]
            mask=other.count(axis=1).to_numpy()>=3
            yy=m-other.median(axis=1).to_numpy()*1000
            train=mask&ok
            rr=yy-x@fit(x[train],yy[train])
            print('omit ref',i,round(compare(ph[mask],rr[mask],night[mask]),2))
        tests=[]
        for f in centers:
            keep=(abs(ph-.5)<.45)&(abs(ph-f)>.03)
            tests.append(compare(ph,y-x@fit(x[keep],y[keep]),night,f))
        print('placebo >= observed',sum(np.array(tests)>=obs),'of',len(tests),'max',round(max(tests),2))
        for w in [.010,.015,.020]:
            print('width',w,round(compare(ph,r,night,width=w),2))
        for z in np.unique(yr):
            keep=yr!=z
            train=keep&ok
            rr=y-x@fit(x[train],y[train])
            print('omit',z,'core exposures removed',sum((~keep)&(abs(ph-.5)<=.015)),round(compare(ph[keep],rr[keep],night[keep]),2))
        for h in [yr<2022,yr>=2022]:
            print('era',min(yr[h]),max(yr[h]),round(compare(ph[h],r[h],night[h]),2))
