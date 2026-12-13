# Run in an empty directory with free space for about 400 MB of public inputs.
# Python 3.11, requests, pyarrow, numpy, scipy, astropy and matplotlib.
from pathlib import Path
import requests
import pyarrow.parquet as pq
import pyarrow.csv as pcsv

sources = {
    's4.zip': 'https://mast.stsci.edu/tesscut/api/v0.1/astrocut?ra=58.813865&dec=-44.223788&x=15&y=15&units=px&sector=4',
    's30.zip': 'https://mast.stsci.edu/tesscut/api/v0.1/astrocut?ra=58.813865&dec=-44.223788&x=15&y=15&units=px&sector=30',
    's31.zip': 'https://mast.stsci.edu/tesscut/api/v0.1/astrocut?ra=58.813865&dec=-44.223788&x=15&y=15&units=px&sector=31',
    's97.zip': 'https://mast.stsci.edu/tesscut/api/v0.1/astrocut?ra=58.813865&dec=-44.223788&x=15&y=15&units=px&sector=97',
    'lc4.fits': 'https://mast.stsci.edu/api/v0.1/Download/file?uri=mast:HLSP/tess-spoc/s0004/target/0000/0002/2059/8108/hlsp_tess-spoc_tess_phot_0000000220598108-s0004_tess_v1_lc.fits',
    'lc30.fits': 'https://mast.stsci.edu/api/v0.1/Download/file?uri=mast:HLSP/tess-spoc/s0030/target/0000/0002/2059/8108/hlsp_tess-spoc_tess_phot_0000000220598108-s0030_tess_v1_lc.fits',
    'lc97.fits': 'https://mast.stsci.edu/api/v0.1/Download/file?uri=mast:HLSP/qlp/s0097/0000/0002/2059/8108/hlsp_qlp_tess_ffi_s0097-0000000220598108_tess_v01_llc.fits',
    'EpochPhotometry_812_001_004.parquet': 'https://gaia-dr4.eu-1.cdn77-storage.com/Gaia/gdr4/Photometry/EpochPhotometry/data/region=812/sector_001/EpochPhotometry_812_001_004.parquet',
    'phot.dat': 'https://api.skymapper.nci.org.au/public/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=csv&QUERY=SELECT+TOP+10000+p.*,i.date+FROM+dr4.photometry+p+JOIN+dr4.images+i+ON+p.image_id=i.image_id+WHERE+p.object_id+IN+(504606505,504606506)',
}
for name, url in sources.items():
    path = Path(name)
    if not path.exists():
        response = requests.get(url, timeout=180)
        response.raise_for_status()
        signature = {'.zip': b'PK', '.fits': b'SIMPLE', '.parquet': b'PAR1', '.dat': b'object_id'}
        if not response.content.startswith(signature[path.suffix]):
            raise ValueError(f'Unexpected response for {name}')
        path.write_bytes(response.content)
    if name.endswith('.parquet'):
        for sid in (4835648428107203200, 4835331910493895680):
            tab = pq.read_table(path, columns=['source_id','g_obs_time','g_mag'],
                                filters=[('source_id','=',sid)])
            pcsv.write_csv(tab, str(sid)+'.csv')

import io, zipfile, csv, hashlib, urllib.request
from pathlib import Path
import numpy as np
from scipy.optimize import least_squares
from astropy.io import fits
from astropy.wcs import WCS

stars = np.array([
[58.81386461190,-44.22378813255,11.939,3.823],
[58.82068983060,-44.22143355041,32.438,39.060],
[58.83267472722,-44.21865556356,0,0],
[58.80452823663,-44.22913934540,5.875,-.956],
[58.80780372629,-44.22900991947,6.053,13.124],
[58.80746920726,-44.21700828823,6.857,-1.966],
[58.81761040391,-44.20620218216,31.317,7.624]])
sky = stars[:,:2] + 4.79*stars[:,2:]/3.6e6
sky[:,0] = stars[:,0]+(sky[:,0]-stars[:,0])/np.cos(np.deg2rad(stars[:,1]))
from scipy.signal import find_peaks
t0=2138.199
allrows=[]
for sector in (4,30,31,97):
    z=zipfile.ZipFile(f's{sector}.zip')
    raw=z.read(z.namelist()[0])
    f=fits.open(io.BytesIO(raw))
    d=f[1].data
    a,b=WCS(f[2].header).all_world2pix(sky,0)[:2]
    ok=(d['QUALITY']==0)&np.isfinite(d['FLUX']).all((1,2))&np.isfinite(d['TIME'])
    t=d['TIME'][ok]
    cube=d['FLUX'][ok].astype(float)
    Y,X=np.mgrid[:15,:15]
    skybg=np.median(cube[:,(X<2)|(X>12)|(Y<2)|(Y>12)],axis=1)
    cube-=skybg[:,None,None]
    def kernel(q):return np.exp(-((X-q[0])**2+(Y-q[1])**2)/(2*.78**2))
    k=kernel(a)
    m=(abs(X-round(a[0]))<=2)&(abs(Y-round(a[1]))<=2)
    weights=k[m]-k[m].mean()
    ap=(X-a[0])**2+(Y-a[1])**2<4
    data=np.column_stack([cube[:,m]@weights/(weights@weights),cube[:,ap].sum(axis=1),skybg,cube[:,m]])
    dt=np.median(np.diff(t))
    print(sector,len(t),dt,np.median(data[:,:3],axis=0),hashlib.sha256(raw).hexdigest())
    for sec,epoch,tag in [(30,2138.21,'event'),(97,3979.063,'event'),(97,3954.03,'second'),(4,1422.867,'second')]:
        if sec!=sector: continue
        keep=abs(t-epoch)<.7
        np.savez(f'{tag}{sector}.npz',t=t[keep],data=data[keep],a=a,b=b,X=X[m],Y=Y[m])
    rows=[]
    for j in range(0,len(t),3 if sector==97 else 1):
        sub=slice(*np.searchsorted(t,t[j]+np.array([-.5,.5])))
        h=t[sub]-t[j]
        if any((h*side>.16).sum()*dt<.18 or ((h*side>0)&(h*side<.1355)).sum()*dt<.085 for side in (-1,1)):continue
        shape=np.clip((.1355-abs(h))/.106,0,1)
        w=np.linalg.pinv(np.stack([np.ones_like(h),h,-shape],axis=1))[2]
        loss=w@data[sub]
        im=loss[3:]
        def err(q):
            v=kernel(q)[m];v-=v.mean()
            return np.linalg.norm(im-im.mean()-max(0,im@v/(v@v))*v)
        rows.append([sector,t[j],*loss[:3],err(a),err(b),np.max(np.abs(w))])
    r=np.array(rows)
    allrows.extend(rows)
    print('count',len(rows),'scatter',np.round(1.4826*np.median(abs(r[:,2:5]-np.median(r[:,2:5],axis=0)),axis=0),3))
    peaks=find_peaks(r[:,2],distance=round(.4/max(dt,1/144)))[0]
    print(r[peaks[np.argsort(-r[peaks,2])[:5]],1:7].round(3))
np.savetxt('scan.csv',allrows,delimiter=',',fmt='%.8f',header='sector,BTJD,peak,aperture,sky,err_faint,err_bright,maxweight')
import numpy as np,zipfile,io,csv
from astropy.io import fits
from astropy.time import Time
from astropy.coordinates import SkyCoord,EarthLocation
from astropy.utils import iers
from scipy.optimize import least_squares
from astropy import units as u
iers.conf.auto_download=False
rng=np.random.default_rng(112)
def profile(h,tc,total,flat):
    return np.clip((total-2*abs(h-tc))/(total-flat),0,1)
times=[]; events=[]; records=[]
for sector,ep,src in [(30,2138.21,'event'),(97,3979.063,'event'),(97,3954.03,'second'),(4,1422.867,'second')]:
    s=np.load(f'{src}{sector}.npz')
    t,data,a,b,x,y=[s[key] for key in ('t','data','a','b','X','Y')]
    z=zipfile.ZipFile(f's{sector}.zip')
    d=fits.open(io.BytesIO(z.read(z.namelist()[0])))[1].data
    ix=np.searchsorted(d['TIME'],t)
    assert np.allclose(d['TIME'][ix],t)
    cube=d['FLUX'][ix].astype(float)
    lc=fits.getdata(f'lc{sector}.fits',1)
    lc=lc[np.isfinite(lc['TIME'])]
    j=np.searchsorted(lc['TIME'],t-.0009)
    if max(abs(lc['TIME'][j]-t))<.001:
        print('time correction',np.median(lc['TIME'][j]-t))
        t=lc['TIME'][j]
    else:print('FFI times')
    h=t-ep
    control=cube[:,0:3,10:13].sum((1,2))-9*data[:,2]
    use=abs(h)<.5 if src=='event' else ((h>-.29)&(h<.072 if sector==97 else h<.17))
    v=data[use,1];w=h[use]
    def fit(values):
        def res(p):
            tc,total,flat,dep,base,slope=p
            return values-base-slope*w+dep*profile(w,tc,total,flat)
        return least_squares(res,[0,.27 if src=='event' else .15,.035,17,np.median(v),0],
            bounds=([-.05,.09,0,0,0,-150],[.05,.41,.085,40,2000,150]),loss='soft_l1',f_scale=4)
    best=fit(v);p=best.x
    n=max(1,round(.03/np.median(np.diff(w))))
    def draw():
        ids=(rng.integers(len(w),size=(len(w)//n+1,1))+np.arange(n)).ravel()[:len(w)]%len(w)
        return fit(v-best.fun+best.fun[ids]).x
    draws=np.array([draw() for _ in range(400)])
    print(sector,len(w),ep+p[0],p.round(5),'boot sd',draws.std(0).round(5))
    times.append(ep+p[0])
    mat=np.column_stack([np.ones_like(w),w,-profile(w,*p[:3])])
    loss=np.linalg.pinv(mat)[2]@np.column_stack([data[use,3:],control[use],data[use,2]])
    def resid(q):
        return q[2]*np.exp(-((x-q[0])**2+(y-q[1])**2)/(2*.78**2))+q[3]-loss[:-2]
    loc=least_squares(resid,[*a,4,0],bounds=([5,5,0,-20],[9,10,30,20])).x
    print('location, dist faint/bright',loc.round(3),np.linalg.norm(loc[:2]-a),np.linalg.norm(loc[:2]-b),
          'control drop %,sky drop',100*loss[-2]/np.median(control[use]),loss[-1])
    for ti,flux,bg,ctrl in zip(t[use],v,data[use,2],control[use]):
        records.append([sector,src,ti,flux,bg,ctrl])
    events.append((ep,w,v,p,control[use],data[use,2],loss[:-2],a,b,x,y))
np.savetxt('events.csv',records,delimiter=',',fmt='%s',header='sector,type,BTJD,aperture_e_s,sky_e_s_pixel,control_e_s')
T,U,V,W=times
P=(U-T)/32
print('P',P,'secondary period',(V-W)/44,'phase',1-(U-V)/P)
star=SkyCoord(58.813865,-44.223788,unit='deg')
site=EarthLocation.from_geodetic(149.066,-31.273,1165)
sm=list(csv.DictReader(open('phot.dat')))
def btjd(mjd):
    at=Time(float(mjd),format='mjd',scale='utc',location=site)
    return (at.tdb+at.light_travel_time(star)).jd-2457000
for obj in ['504606505','504606506']:
    for band in 'gr':
        row=[r for r in sm if r['filter']==band and r['object_id']==obj and r['mag_psf'] and r['flags']=='0']
        one=next(r for r in row if r['date'].startswith('57699'))
        base=[float(r['mag_psf']) for r in row if r!=one]
        A=btjd(one['date'])
        print(obj,band,len(base),A,A-(T-25*P),float(one['mag_psf'])-np.median(base),one['e_mag_psf'],np.std(base))
g=list(csv.DictReader(open('4835648428107203200.csv')))
gt=Time(np.array([float(r['g_obs_time']) for r in g])+2455197.5,format='jd',scale='tcb').tdb.jd-2457000
gm=np.array([float(r['g_mag'] or 'nan') for r in g])
print('Gaia',np.nanmedian(gm),np.isfinite(gm).sum())
for j in np.argsort(-gm)[:2]:
    print(gt[j],gm[j],gt[j]-(T-24*P),gt[j]-(V-55*P))
scan=np.loadtxt('scan.csv',delimiter=',')
trials=[]
for n in range(1,101):
    p=(U-T)/n
    def nearest(q,epoch=T):
        return (q-epoch+p/2)%p-p/2
    hits=scan[(abs(nearest(scan[:,1]))<.012)&(abs(scan[:,1]-T)>.3)&(abs(scan[:,1]-U)>.3)]
    trials.append([n,p,nearest(A),nearest(gt[np.nanargmax(gm)],V),nearest(W,V),len(hits),max(hits[:,2],default=np.nan)])
np.savetxt('aliases.csv',trials,delimiter=',',fmt='%.8f',header='cycles,P_days,SM_offset_d,Gaia_secondary_offset_d,S4_secondary_offset_d,extra_scan_centers,max_extra_amplitude')
print('SkyMapper matches', [r for r in trials if abs(r[2])<.16])
print('other viable cycles',[r[0] for r in trials if not r[5]])
# Three TESS epochs require at least one same-phase pair for a two-eclipse orbit.
# Anchor TESS centers at measured values. Allow 0.20 d for Gaia and SkyMapper.
import itertools
anchors=[T,U,V]
extra=[A,gt[np.nanargmax(gm)],gt[np.argsort(-gm)[1]]]
def dist(q,z,p):return abs((q-z+p/2)%p-p/2)
solutions=[]
for i,j in itertools.combinations(range(3),2):
    z1,z2=anchors[i],anchors[j]
    z3=anchors[3-i-j]
    for k in range(1,int(abs(z1-z2)/15)+1):
        period=abs(z1-z2)/k
        if any(min(dist(q,z1,period),dist(q,z3,period))>.2 for q in extra):continue
        if dist(z3,z1,period)<.2:continue
        other=scan[(dist(scan[:,1],z1,period)<.012)&(abs(scan[:,1]-z1)>.3)&(abs(scan[:,1]-z2)>.3)]
        solutions.append([i,j,k,period,len(other),max(other[:,2],default=np.nan)])
print('free pairs',solutions)
# Fold known Gaia eclipsing binary as positive control, testing the supplied period.
gctrl=list(csv.DictReader(open('4835331910493895680.csv')))
ct=np.array([float(r['g_obs_time']) for r in gctrl if r['g_mag']])
cm=np.array([float(r['g_mag']) for r in gctrl if r['g_mag']])
def string(t,m,p):
    v=m[np.argsort(t%p)]
    return np.mean((v-np.roll(v,1))**2)
print('Gaia control',len(ct),string(ct,cm,1.5913),np.median([string(ct,rng.permutation(cm),1.5913) for _ in range(500)]))
# Check other reductions under a fixed width fitting window.
for sec,tc,col in [(30,T,'SAP_FLUX'),(30,T,'PDCSAP_FLUX'),(97,U,'SAP_FLUX')]:
    lc=fits.getdata(f'lc{sec}.fits',1)
    take=(abs(lc['TIME']-tc)<.55)&np.isfinite(lc[col])&(lc['QUALITY']==0)
    w=lc['TIME'][take]-tc;v=lc[col][take].astype(float)
    v*=1000/np.median(v)
    print('pipeline',sec,col,len(v),tc+fit(v).x[0],fit(v).x[1:4])
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
fig,axs=plt.subplots(2,2,figsize=(10,6.3),sharex=True,sharey=True)
fig.subplots_adjust(left=.09,right=.975,bottom=.16,top=.81,hspace=.47,wspace=.1)
for ax,index,title in zip(axs.flat,[0,1,3,2],['Sector 30   /   15 Oct 2020','Sector 97   /   30 Oct 2025','Sector 4   /   31 Oct 2018   ·   flagged','Sector 97   /   05 Oct 2025   ·   partial']):
    ep,w,v,p,ctrl,bg,im,a,b,x,y=events[index]
    color='#056a72' if index<2 else '#a34d21'
    hours=(w-p[0])*24
    norm=(v/(p[4]+p[5]*w)-1)*100
    ax.axhline(0,c='#a0abb2',lw=.8)
    ax.scatter(hours,norm,s=9,alpha=.27,c=color,edgecolors='none')
    for l in np.arange(-6,6,.5):
        take=(hours>=l)&(hours<l+.5)
        if take.any():ax.scatter(hours[take].mean(),norm[take].mean(),s=16,c=color,zorder=4)
    grid=np.linspace(max(-6,min(hours)),min(6,max(hours)),300)
    ax.plot(grid,-100*p[3]*profile(grid/24,0,p[1],p[2])/p[4],color='#152944',lw=1.5)
    ax.set(xlim=(-6,6),ylim=(-2.95,1.25))
    ax.spines[['top','right']].set_visible(False)
    ax.set_title(title,loc='left',fontsize=11,color=color,weight='bold')
    if index in (0,3):ax.set_ylabel('Flux change (%)')
    if index in (2,3):ax.set_xlabel('Hours from fitted center')
fig.text(.09,.929,'TIC 220598107    /    Evidence for a 57.5266-day orbit',fontsize=17,weight='bold',color='#152944')
fig.text(.09,.881,'Longer events above, shorter candidates below. The aperture includes the bright neighbor.',fontsize=11)
fig.text(.09,.035,'NASA TESS   •   Sky-subtracted pixels, 30-minute means and trapezoid fits. Blank intervals have no fitted data.',fontsize=9)
fig.savefig('orbit.png',dpi=125)
from astropy.time import Time
for t in [V+8*P,U+8*P]:print(t,Time(2457000+t,format='jd',scale='tdb').iso)
for n in (64,96):
    q=(U-T)/n
    dd=scan[(abs((scan[:,1]-T+q/2)%q-q/2)<.012)&(abs(scan[:,1]-T)>.3)&(abs(scan[:,1]-U)>.3)]
    print(n,dd[:,:3])
