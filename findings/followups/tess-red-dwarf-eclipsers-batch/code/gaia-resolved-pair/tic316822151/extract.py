"""Optional rebuild from locally downloaded public source products. No network access.
Run with: python extract.py path-to-source-directory path-to-new-output-directory
"""
from pathlib import Path
import sys,hashlib,json,io
from zipfile import ZipFile
import numpy as np
import pandas as pd
from astropy.io import fits
from astropy.wcs import WCS
from scipy.optimize import least_squares

R,U=map(Path,sys.argv[1:3])
meta=json.loads(Path(__file__).with_name('sources.json').read_text())
for name,m in meta.items():
    if name=='gaiaDR4.txt':continue
    if hashlib.sha256((R/name).read_bytes()).hexdigest()!=m['sha256']:
        print('Check source revision or regenerated archive bytes:',name)
U.mkdir(parents=True,exist_ok=False)
target=pd.read_csv(R/'catalog.csv').query('tic==316822151').iloc[0]
P,E=target.period_d,target.epoch_bjd_tdb
assert (P,E,target.sec_phase)==(5.02091,2459392.3229,.921)
def arr(x):
    return np.array([float(i) if i.strip() else np.nan for i in x.strip('()').split(',')])

def diagnostics(r):
    # Sum the central 6 AL samples after estimating a local level from each strip's outer two on either end.
    sizes=arr(r.n_samp_al)[1:].astype(int)
    samples=arr(r.af19_samples)
    assert len(samples)>=sum(sizes)
    af=np.split(samples,np.cumsum(sizes)[:-1])[1:8]
    result={}
    for j,row in enumerate(af,2):
        assert len(row)>=12
        result[f'core{j}']=row[len(row)//2-3:len(row)//2+3].sum()-6*np.median(np.r_[row[:2],row[-2:]])
        result[f'af{j}']=arr(r.af_flux)[j-1]
    # Sky Mapper samples span 20 along-scan by 3 across-scan. Use outer AL rows for a local baseline.
    assert arr(r.n_samp_al)[0]==20 and arr(r.n_samp_ac)[0]==3
    sm=arr(r.sm_samples).reshape(20,3)
    base=np.nanmedian(np.r_[sm[:4,:].ravel(),sm[-4:,:].ravel()])
    for n in [2,4,6]:
        result[f'smcore{n}']=np.sum(sm[10-n//2:10+n//2,:]-base)
    return result

def gaia(star):
    fn='316822151'+('' if star=='A' else 'Bx')+'.zip'
    g=pd.read_csv(R/fn)
    for k in ['IMAGE','PHOTOMETRY_CCD']:
        other=pd.read_csv(R/(star+k+'.zip'))
        g=g.merge(other,how='left',on=['source_id','transit_id'],validate='one_to_one',suffixes=('','_'+k))
    g['star']=star
    g['angle_deg']=g.scan_pos_angle.apply(lambda x:arr(x)[4])
    g['sm_AL_mas']=g.sample_size_al.apply(lambda x:arr(x)[0])
    g['sm_AC_mas']=g.sample_size_ac.apply(lambda x:arr(x)[0])
    columns='star source_id transit_id g_obs_time g_flux g_flux_error g_n_obs sm_flux sm_flux_error angle_deg ccd_row sm_AL_mas sm_AC_mas gates phot_ccd_proc_flags ccd_proc_flags'.split()
    return pd.concat([g[columns],pd.DataFrame([diagnostics(v) for v in g.itertuples()])],axis=1)
pd.concat([gaia('A'),gaia('B')]).to_csv(U/'gaia.csv',index=False,float_format='%.14g')

z=pd.read_csv(R/'316822151ztf.csv')
z=z[z.filtercode.isin(['zg','zr'])].copy()
z['east_arcsec']=(z.ra-target.ra_deg_j2016)*3600*np.cos(np.deg2rad(target.dec_deg_j2016))
z['north_arcsec']=(z.dec-target.dec_deg_j2016)*3600
z['mjd_day']=np.floor(z.mjd).astype(int)
z['t_mid_utc_mjd']=z.mjd+z.exptime/172800
z['flux_rel']=10**(-.4*(z.mag-z.groupby('oid').mag.transform('median')))
z=z['oid expid filtercode catflags magerr mjd_day t_mid_utc_mjd flux_rel east_arcsec north_arcsec'.split()]
z.to_csv(U/'ztf.csv',index=False,float_format='%.13g')

def aperture(sec):
    with ZipFile(R/f'cut{sec}.zip') as z:
        with fits.open(io.BytesIO(z.read(z.namelist()[0]))) as h:
            xc,yc=WCS(h[2].header,naxis=2).all_world2pix([[target.ra_deg_j2016,target.dec_deg_j2016]],0)[0]
            a=h[1].data
            y,x=np.indices((5,5))
            dist=np.hypot(x-xc,y-yc)
            valid=(a['QUALITY']==0)&np.isfinite(a['FLUX']).all(axis=(1,2))&np.isfinite(a['TIME'])
            cube=a['FLUX'][valid].astype(float)
            t=a['TIME'][valid]+2457000
    border=(x==0)|(x==4)|(y==0)|(y==4)
    for radius in [0.85,1.15,1.45,1.80]:
        m=dist<radius
        ref=cube[:,dist>2.1]
        aperture_sum=cube[:,m].sum(axis=1)
        for name,bg in [('far_median',np.median(ref,axis=1)),('far_q25',np.percentile(ref,25,axis=1)),('rim',np.median(cube[:,border&~m],axis=1)),('constant',np.full(len(t),np.median(ref)))]:
            yield t,aperture_sum-bg*m.sum(),radius,name,int(m.sum())
def events(t,y,losses):
    dt=np.nanmedian(np.diff(t))*24
    phase=((t-E+P/2)%P-P/2)*24
    n=np.rint((t-E)/P)
    for k in np.unique(n):
        v=(n==k)&(abs(phase)<3)
        if (v&(abs(phase)<.55)).sum()<min(4,round(.8/dt)) or (v&(phase<-.75)).sum()<2 or (v&(phase>.75)).sum()<2:continue
        x=phase[v]
        scale=np.median(y[v])
        if scale<=0:continue
        a=y[v]/scale
        sampled=x[:,None]+np.linspace(-.45,.45,10)*dt
        def err(u):
            c,w,d,b,m=u
            return a-(b+m*x-d*np.mean(np.maximum(0.,1-((sampled-c)/w)**2)**1.5,axis=1))
        for loss in losses:
            sol=least_squares(err,[0.,.6,.18,1.,0],loss=loss,f_scale=.008,bounds=([-.66,.18,0,.7,-.05],[.66,1.15,.45,1.3,.05]),max_nfev=90)
            yield int(k),loss,*sol.x[:3],np.median(abs(sol.fun)),sol.success
cases=[]
for sec in [40,53,54,81]:
    f=fits.getdata(R/f'q{sec}.fits')
    v=(f['QUALITY']==0)&np.isfinite(f['SAP_FLUX'])&np.isfinite(f['TIME'])
    for trial in events(f['TIME'][v]+2457000,f['SAP_FLUX'][v].astype(float),['soft_l1']):
        cases.append([sec,0,'QLP_SAP',0,*trial])
for sec in [26,74,79,80]:
    for t,y,r,bg,N in aperture(sec):
        if sec==80 and (r!=1.45 or bg!='far_median'):continue
        for trial in events(t,y,['linear','soft_l1','cauchy'] if sec!=80 else ['soft_l1']):
            cases.append([sec,r,bg,N,*trial])
F=pd.DataFrame(cases,columns=['sector','radius','background','npix','cycle','loss','residual_h','halfwidth_h','depth','medabs','converged'])
F.to_csv(U/'tess.csv',index=False,float_format='%.11g')
