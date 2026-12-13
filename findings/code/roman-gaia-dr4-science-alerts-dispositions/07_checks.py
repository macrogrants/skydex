import os
for _v in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):
    os.environ[_v]='1'
import glob,re,io,requests,numpy as np,pandas as pd
from matplotlib.path import Path
W='work/muse_gaiadr4alert'; os.makedirs(f'{W}/roman',exist_ok=True)
def sep_as(ra1,dc1,ra2,dc2):
    ra1,dc1,ra2,dc2=map(np.deg2rad,[ra1,dc1,ra2,dc2]); c=np.sin(dc1)*np.sin(dc2)+np.cos(dc1)*np.cos(dc2)*np.cos(ra1-ra2)
    return np.rad2deg(np.arccos(np.clip(c,-1,1)))*3600
def poly(s):
    n=[float(x) for x in re.findall(r'-?\d+\.\d+(?:[eE][-+]?\d+)?',str(s))]; return list(zip(n[0::2],n[1::2]))
def inpoly(ra,dc,p): return Path(p).contains_point((ra%360,dc))
log=[]
# --- Gaia18ajn: wcs footprint + L4 cat download for containing detector ---
ra,dc=267.400348457616,-30.92916822598705
ex=pd.read_csv('data/index/exposures_1054.csv')
target_exps=['r0105403008001001007_0003','r0105403009001001007_0003']
extra=[]
for expid in target_exps:
    row=ex[ex.exp==expid].iloc[0]; filt=str(row.filt).lower()
    pra,pdc=ra,dc  # pm unknown (NaN in cone row) - use alert position, flagged in log
    found=None
    for det in range(1,19):
        key=f'roman/public/1054/L2/{expid}_wfi{det:02d}_{filt}_wcs.asdf'
        try:
            r=requests.get('https://stpubdata.s3.amazonaws.com/'+key,timeout=60)
            if r.status_code!=200: continue
            m=re.search(rb'POLYGON ICRS ([0-9.\-eE \r\n]+?),',r.content)
            if not m: log.append(f'{expid} wfi{det:02d}: no POLYGON found in wcs bytes'); continue
            p=poly(m.group(1).decode())
            if inpoly(pra,pdc,p): found=(det,key); break
        except Exception as e: log.append(f'{expid} wfi{det:02d} ERR {e}')
    log.append(f'18ajn {expid} filt={filt} containing_det={found}')
    if found:
        det,key=found; k2=f'roman/public/1054/L4/{expid}_wfi{det:02d}_{filt}_cat.parquet'
        r=requests.get('https://stpubdata.s3.amazonaws.com/'+k2,timeout=300)
        log.append(f'18ajn L4 download {k2} status={r.status_code} bytes={len(r.content)}')
        if r.status_code==200:
            df=pd.read_parquet(io.BytesIO(r.content),columns=['ra_psf','dec_psf','psf_flux','psf_flux_err','x_psf','y_psf','is_extended','sharpness'])
            ok=np.isfinite(df.ra_psf.values)&np.isfinite(df.dec_psf.values)
            s=np.full(len(df),np.inf); s[ok]=sep_as(df.ra_psf.values[ok],df.dec_psf.values[ok],pra,pdc); j=int(np.argmin(s))
            f=float(df.psf_flux.iloc[j]); fe=float(df.psf_flux_err.iloc[j]); mag=31.4-2.5*np.log10(f) if f>0 else np.nan
            extra.append(dict(name='Gaia18ajn',source_id='4055930105240300288',prog='1054',exp=expid,filt=filt,mjd=float(row.mjd_mid),start=str(row.start),pra=pra,pdc=pdc,pmflag='PM-UNKNOWN',covered=True,sep_as=float(s[j]),ra_psf=float(df.ra_psf.iloc[j]),dec_psf=float(df.dec_psf.iloc[j]),mag=mag,mag_err=1.0857*fe/f if f>0 else np.nan,snr=f/fe if fe>0 else np.nan,det=det,x_psf=float(df.x_psf.iloc[j]),y_psf=float(df.y_psf.iloc[j]),is_extended=bool(df.is_extended.iloc[j]),sharpness=float(df.sharpness.iloc[j]),nsrc_10arcmin=int((s<600).sum())))
            log.append(f'18ajn nearest sep={float(s[j]):.2f}as mag={mag:.2f}')
if extra:
    E=pd.DataFrame(extra); E.to_csv(f'{W}/roman_rows_18ajn_extra.csv',index=False)
    R=pd.read_csv(f'{W}/roman_rows.csv',dtype={'source_id':str}); R2=pd.concat([R,E],ignore_index=True); R2.to_csv(f'{W}/roman_rows.csv',index=False)
    log.append(f'appended {len(E)} rows to roman_rows.csv')
# --- Gaia19epj latent/persistence catalog test ---
log.append('--- latent test Gaia19epj Oct8 f213 exposures ---')
R=pd.read_csv(f'{W}/roman_rows.csv',dtype={'source_id':str})
g=R[(R['name']=='Gaia19epj')&(R.covered==True)].sort_values('mjd')
exs=ex.sort_values('mjd_mid').reset_index(drop=True)
for _,r in g.iterrows():
    expid=str(r.exp); filt=str(r.filt)
    files=sorted(glob.glob(f'work/bulge/cat/{filt}/*{expid}*.npz'))
    detfile=None; xy=None
    for fn in files:
        z=np.load(fn); sr=str(z['s_region']) if 's_region' in z.files else ''
        if sr and inpoly(float(r.ra_psf),float(r.dec_psf),poly(sr)):
            d=np.hypot(z['x_psf']-r.x_psf if pd.notna(r.x_psf) else np.nan, z['y_psf']-r.y_psf if pd.notna(r.y_psf) else np.nan)
            # find cluster source pixel directly: nearest source to ra_psf
            dra=(z['ra_psf'].astype(float)-float(r.ra_psf))*np.cos(np.deg2rad(float(r.dec_psf)))*3600; ddc=(z['dec_psf'].astype(float)-float(r.dec_psf))*3600; ss=np.hypot(dra,ddc); jj=int(np.nanargmin(ss))
            detfile=fn; xy=(float(z['x_psf'][jj]),float(z['y_psf'][jj])); break
    detname=re.search(r'(wfi\d+)',detfile).group(1) if detfile else '?'
    log.append(f"{expid} {filt} detfile={detname} cluster_pixel={xy} mag={float(r.mag):.2f}")
    if detfile is None or xy is None: continue
    idx=int(exs.index[exs.exp==expid][0])
    for back in (1,2):
        if idx-back<0: continue
        pe=exs.iloc[idx-back]; pf=str(pe.filt).lower(); pexp=str(pe.exp)
        fn=f'work/bulge/cat/{pf}/{pexp}_{detname}_{pf}.npz'
        if not os.path.exists(fn): log.append(f'  prev-{back} {pexp} ({pf}) same-det cache MISSING'); continue
        z=np.load(fn); xx=z['x_psf'].astype(float); yy=z['y_psf'].astype(float); ok=np.isfinite(xx)&np.isfinite(yy); d=np.full(len(xx),np.inf); d[ok]=np.hypot(xx[ok]-xy[0],yy[ok]-xy[1]); jj=int(np.argmin(d))
        f=float(z['psf_flux'][jj]); mag=31.4-2.5*np.log10(f) if f>0 else np.nan
        log.append(f'  prev-{back} {pexp} ({pf}) nearest_same_pixel dist={float(d[jj]):.2f}px mag={mag:.2f} (bright>=17AB: {mag<17})')
open(f'{W}/checks_log.txt','w').write(chr(10).join(log)+chr(10)); print(chr(10).join(log))
