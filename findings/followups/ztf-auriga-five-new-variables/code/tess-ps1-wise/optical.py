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
import csv
stars=list(csv.DictReader(open("findings/code/ztf-auriga-five-new-variables/catalog.csv")))
download('744215400018835.csv','https://irsa.ipac.caltech.edu/cgi-bin/ZTF/nph_light_curves?ID=744215400018835&FORMAT=CSV&BAD_CATFLAGS_MASK=32768')
download('ps1.csv','https://catalogs.mast.stsci.edu/api/v0.1/panstarrs/dr2/detection.csv?ra=81.431969&dec=49.918133&radius=0.0002777777777777778&columns=%5BobjID%2CobsTime%2CfilterID%2CpsfFlux%2CpsfFluxErr%2CpsfQfPerfect%2Cra%2Cdec%2CexpTime%5D')
download('744210200003054.csv','https://irsa.ipac.caltech.edu/cgi-bin/ZTF/nph_light_curves?ID=744210200003054&FORMAT=CSV&BAD_CATFLAGS_MASK=32768')
download('ps2.csv','https://catalogs.mast.stsci.edu/api/v0.1/panstarrs/dr2/detection.csv?ra=82.32692&dec=49.411167&radius=0.0002777777777777778&columns=%5BobjID%2CobsTime%2CfilterID%2CpsfFlux%2CpsfFluxErr%2CpsfQfPerfect%2Cra%2Cdec%2CexpTime%5D')
download('744215400014187.csv','https://irsa.ipac.caltech.edu/cgi-bin/ZTF/nph_light_curves?ID=744215400014187&FORMAT=CSV&BAD_CATFLAGS_MASK=32768')
download('ps3.csv','https://catalogs.mast.stsci.edu/api/v0.1/panstarrs/dr2/detection.csv?ra=81.027252&dec=50.079041&radius=0.0002777777777777778&columns=%5BobjID%2CobsTime%2CfilterID%2CpsfFlux%2CpsfFluxErr%2CpsfQfPerfect%2Cra%2Cdec%2CexpTime%5D')
download('744215400004683.csv','https://irsa.ipac.caltech.edu/cgi-bin/ZTF/nph_light_curves?ID=744215400004683&FORMAT=CSV&BAD_CATFLAGS_MASK=32768')
download('ps4.csv','https://catalogs.mast.stsci.edu/api/v0.1/panstarrs/dr2/detection.csv?ra=81.233284&dec=50.430714&radius=0.0002777777777777778&columns=%5BobjID%2CobsTime%2CfilterID%2CpsfFlux%2CpsfFluxErr%2CpsfQfPerfect%2Cra%2Cdec%2CexpTime%5D')
download('744211100024350.csv','https://irsa.ipac.caltech.edu/cgi-bin/ZTF/nph_light_curves?ID=744211100024350&FORMAT=CSV&BAD_CATFLAGS_MASK=32768')
download('ps5.csv','https://catalogs.mast.stsci.edu/api/v0.1/panstarrs/dr2/detection.csv?ra=80.821602&dec=49.310955&radius=0.0002777777777777778&columns=%5BobjID%2CobsTime%2CfilterID%2CpsfFlux%2CpsfFluxErr%2CpsfQfPerfect%2Cra%2Cdec%2CexpTime%5D')
"""Compare fixed ZTF r templates against earlier PS1 observations."""
import csv
import numpy as np
from astropy.coordinates import SkyCoord, EarthLocation
from astropy.time import Time
from astropy.utils import iers
iers.conf.auto_download=False

def matrix(phase,k):
    a=2*np.pi*phase[...,None]*np.arange(1,k+1)
    return np.concatenate([np.cos(a),np.sin(a)],axis=-1)

def center(arr,band):
    out=arr.copy()
    for b in np.unique(band):
        j=band==b
        out[...,j]-=out[...,j].mean(axis=-1,keepdims=True)
    return out

def score(pred,y,band):
    x=center(pred,band)
    z=center(y,band)
    return (x@z)/np.sqrt(np.sum(x*x,axis=-1)*(z@z))

def run(i,row):
    p,t0=float(row['P_d']),float(row['T0_HMJD_min'])
    ra,dec=map(float,[row['ra_deg'],row['dec_deg']])
    z=np.genfromtxt(row['ztf_oid_r']+'.csv',delimiter=',',names=True)
    z=z[(z['catflags']==0)&(z['magerr']>0)]
    k=10 if i<=2 else 4
    phase=(z['hjd']-2400000.5-t0)/p
    a=np.column_stack([np.ones(len(z)),matrix(phase,k)])
    use=np.ones(len(z),bool)
    for _ in range(3):
        w=1/z['magerr'][use]
        coef=np.linalg.lstsq(a[use]*w[:,None],z['mag'][use]*w,rcond=None)[0]
        use=abs(z['mag']-a@coef)<5*z['magerr']
    d=np.genfromtxt(f'ps{i}.csv',delimiter=',',names=True)
    good=(d['psfQfPerfect']>=.85)&(d['psfFlux']>0)&(d['psfFluxErr']>0)&(d['psfFlux']/d['psfFluxErr']>=20)
    d=d[good]
    t=Time(d['obsTime']+d['expTime']/172800,format='mjd',scale='utc',location=EarthLocation.from_geodetic(-156.26,20.71,3055))
    dt=t.mjd+t.light_travel_time(SkyCoord(ra,dec,unit='deg'),'heliocentric').to_value('day')-t0
    y=-2.5*np.log10(d['psfFlux'])
    b=d['filterID']
    night=np.floor(t.mjd)
    def model(ph):return matrix(ph,k)@coef[1:]
    x=model(dt/p)
    r=score(x,y,b)
    ctrl=score(model(dt/p+np.arange(1,1000)[:,None]/1000),y,b)
    frequencies=(1+np.random.default_rng(134).uniform(-.05,.05,5000))/p
    random=score(model(frequencies[:,None]*dt),y,b)
    loo=[score(x[night!=n],y[night!=n],b[night!=n]) for n in np.unique(night)]
    print(i,len(z),len(y),len(np.unique(night)),round(t.mjd.min()),round(t.mjd.max()),round(r,3),sum(ctrl>=r),sum(random>=r),round(min(loo),3),round(max(loo),3),round(score(model(dt/p+.5),y,b),3))
    return dt/p%1,center(x,b),center(y,b),b,night

if __name__=='__main__':
    for i,row in enumerate(csv.DictReader(open('findings/code/ztf-auriga-five-new-variables/catalog.csv')),1):
        run(i,row)
