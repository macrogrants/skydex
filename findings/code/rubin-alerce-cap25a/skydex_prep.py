"""Refit the two unpublished objects on all detections, derive full elements, and run novelty checks."""
import sys,gzip,json,warnings; sys.path.insert(0,'code'); warnings.filterwarnings('ignore')
import numpy as np,pandas as pd,orbfit,requests
from astropy.time import Time
from orbfit import MU
R=pd.read_pickle('data/tapall_objects.pkl'); D=pd.read_pickle('data/tapall_unk_det.pkl')
EPS=np.radians(23.4392911)
def full_el(X,V):
    c,s=np.cos(EPS),np.sin(EPS); M=np.array([[1,0,0],[0,c,s],[0,-s,c]]); x=M@X; v=M@V
    r=np.linalg.norm(x); h=np.cross(x,v); n=np.cross([0,0,1],h); ev=np.cross(v,h)/MU-x/r; e=np.linalg.norm(ev)
    a=1/(2/r-v@v/MU); i=np.degrees(np.arccos(h[2]/np.linalg.norm(h))); node=np.degrees(np.arctan2(n[1],n[0]))%360
    peri=np.degrees(np.arccos(np.clip(n@ev/np.linalg.norm(n)/e,-1,1))); peri=360-peri if ev[2]<0 else peri
    nu=np.arccos(np.clip(ev@x/e/r,-1,1)); nu=2*np.pi-nu if x@v<0 else nu
    E=2*np.arctan2(np.sqrt(1-e)*np.sin(nu/2),np.sqrt(1+e)*np.cos(nu/2)); M0=np.degrees(E-e*np.sin(E))%360
    return dict(a=a,e=e,i=i,node=node,peri=peri,M0=M0,n=np.degrees(np.sqrt(MU/a**3)),q=a*(1-e),Q=a*(1+e),r=r)
out={}
for ix,name in [(48,'CAP25A')]:
    u=R.loc[ix]; d=D[D.oid.isin(u.oids)].sort_values('mjd').drop_duplicates('mjd').reset_index(drop=True)
    d['utc']=d.mjd-37/86400.; d['night']=np.floor(d.mjd-0.6).astype(int)
    f=orbfit.fit(d.utc.values,d.ra.values,d.dec.values,np.array(['X05']*len(d)),sig=0.1)
    res=np.hypot(*f['res'].reshape(2,-1)) if np.ndim(f['res'])==1 else None
    # iterative 3-sigma clip for the many-detection object
    for _ in range(3):
        ra,dec,rho,_x=orbfit.ephem(f,d.utc.values,np.array(['X05']*len(d)))
        sep=np.hypot((d.ra-ra)*np.cos(np.radians(dec)),d.dec-dec)*3600
        keep=sep<max(0.35,3*np.sqrt((sep**2).mean()/2))
        if keep.all(): break
        d=d[keep].reset_index(drop=True); f=orbfit.fit(d.utc.values,d.ra.values,d.dec.values,np.array(['X05']*len(d)),sig=0.1)
    ra,dec,rho,_x=orbfit.ephem(f,d.utc.values,np.array(['X05']*len(d)))
    d['res']=np.hypot((d.ra-ra)*np.cos(np.radians(dec)),d.dec-dec)*3600
    el=full_el(f['X'],f['V']); el['epoch_jd']=f['tref']+2400000.5; el['sig_r']=f['sig_d']; el['rms']=f['rms']; el['rho']=float(np.mean(rho))
    print('\n==',name,'ndet',len(d),'nights',d.night.nunique(),sorted(d.night.unique()),'arc %.2f d'%(d.utc.max()-d.utc.min()))
    print({k:round(float(v),5) for k,v in el.items()})
    print(d.groupby('band').agg(n=('mag','size'),mag=('mag','median'),snr=('snr','median'),rel=('reliability','median')).round(2))
    # also fits at fixed distances to show the range allowed
    for rr in [el['r']-3*f['sig_d'],el['r']+3*f['sig_d']]:
        g=orbfit.fit(d.utc.values,d.ra.values,d.dec.values,np.array(['X05']*len(d)),sig=0.1,dgrid=[rr]); print('  alt r0=%.1f -> r=%.2f rms=%.3f a=%.1f e=%.2f'%(rr,g['el']['r'],g['rms'],g['el']['a'],g['el']['e']))
    # JPL small-body identification, all bodies, at first epoch
    t=Time(d.utc[0],format='mjd')
    from astropy.coordinates import Angle; import astropy.units as U
    rs=Angle(d.ra[0],U.deg).to_string(unit=U.hour,sep='-',precision=2,pad=True); ds=Angle(abs(d.dec[0]),U.deg).to_string(unit=U.deg,sep='-',precision=1,pad=True); ds=('M' if d.dec[0]<0 else '')+ds
    j=requests.get('https://ssd-api.jpl.nasa.gov/sb_ident.api',params={'sb-kind':'a','mpc-code':'X05','obs-time':t.strftime('%Y-%m-%d_%H:%M:%S'),'fov-ra-center':rs,'fov-dec-center':ds,'fov-ra-hwidth':0.5,'fov-dec-hwidth':0.5,'two-pass':'true','mag-required':'false'},timeout=300).json()
    print('JPL fields',j.get('fields_second_pass')); rows=j.get('data_second_pass',[])
    slow=[x for x in rows if abs(float(x[7]))<8 and abs(float(x[8]))<8]; near=sorted(rows,key=lambda x:float(x[5]))[:3]
    print('JPL n=',len(rows),'slow movers (<8"/h):',slow,'\n nearest:',near)
    jc=requests.get('https://ssd-api.jpl.nasa.gov/sb_ident.api',params={'sb-kind':'c','mpc-code':'X05','obs-time':t.strftime('%Y-%m-%d_%H:%M:%S'),'fov-ra-center':rs,'fov-dec-center':ds,'fov-ra-hwidth':0.5,'fov-dec-hwidth':0.5,'two-pass':'true','mag-required':'false'},timeout=300).json()
    print('JPL comets:',jc.get('n_second_pass'),jc.get('data_second_pass'))
    d['name']=name; out[name]=(d,el)
pd.to_pickle(out,'data/skydex_prep.pkl')
# ITF check: X05 lines near our detections in time
import re
want={n:[(r.utc,r.ra,r.dec) for r in d.itertuples()] for n,(d,el) in out.items()}
tmin=min(d.utc.min() for d,_ in out.values())
hits={n:set() for n in want}; nx=0
for line in gzip.open('data/mpc/itf.txt.gz','rt',errors='ignore'):
    if line[77:80]!='X05': continue
    nx+=1
    try:
        y,mo,dd=int(line[15:19]),int(line[20:22]),float(line[23:32]); 
        if y<2026: continue
        mjd=Time(f'{y}-{mo:02d}-{int(dd):02d}').mjd+dd%1
        ra=15*(int(line[32:34])+int(line[35:37])/60+float(line[38:44])/3600); sg=-1 if line[44]=='-' else 1; de=sg*(int(line[45:47])+int(line[48:50])/60+float(line[51:56])/3600)
    except Exception: continue
    for n,L in want.items():
        for (t,a,b) in L:
            if abs(t-mjd)<3e-4 and abs(b-de)<1e-3 and abs((a-ra)*np.cos(np.radians(b)))<1e-3: hits[n].add(line[:12].strip())
print('ITF X05 lines',nx,'matches',hits)
