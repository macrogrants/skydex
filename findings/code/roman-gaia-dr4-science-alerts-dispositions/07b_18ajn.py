import os
for _v in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):
    os.environ[_v]='1'
import io,re,requests,numpy as np,pandas as pd
from matplotlib.path import Path
W='work/muse_gaiadr4alert'
ra,dc=267.400348457616,-30.92916822598705
ex=pd.read_csv('data/index/exposures_1054.csv'); ex['d']=np.hypot((ex.ra_ref-ra)*np.cos(np.deg2rad(dc)),ex.dec_ref-dc)
cand=ex.sort_values('d').groupby([ex.ra_ref.round(2),ex.dec_ref.round(2)]).head(1).nsmallest(10,'d')
log=[]; extra=[]
def sep_as(a,b,c,d):
    a,b,c,d=map(np.deg2rad,[a,b,c,d]); cc=np.sin(b)*np.sin(d)+np.cos(b)*np.cos(d)*np.cos(a-c); return np.rad2deg(np.arccos(np.clip(cc,-1,1)))*3600
for _,row in cand.iterrows():
    expid=str(row.exp); filt=str(row.filt).lower(); found=None
    for det in range(1,19):
        key=f'roman/public/1054/L2/{expid}_wfi{det:02d}_{filt}_wcs.asdf'
        try:
            r=requests.get('https://stpubdata.s3.amazonaws.com/'+key,timeout=60)
            if r.status_code!=200: continue
            m=re.search(rb'POLYGON ICRS ([0-9.\-eE \r\n]+?),',r.content)
            if not m: continue
            nums=[float(x) for x in re.findall(r'-?\d+\.\d+',m.group(1).decode())]; poly=list(zip(nums[0::2],nums[1::2]))
            if Path(poly).contains_point((ra,dc)): found=det; break
        except Exception as e: log.append(f'{expid} wfi{det} ERR {repr(e)[:100]}')
    log.append(f'{expid} {filt} pointing_d={row.d:.3f}deg containing_det={found}')
    if found:
        k2=f'roman/public/1054/L4/{expid}_wfi{found:02d}_{filt}_cat.parquet'
        r=requests.get('https://stpubdata.s3.amazonaws.com/'+k2,timeout=300); log.append(f' L4 {k2} status={r.status_code} bytes={len(r.content)}')
        if r.status_code==200:
            df=pd.read_parquet(io.BytesIO(r.content),columns=['ra_psf','dec_psf','psf_flux','psf_flux_err','x_psf','y_psf','is_extended','sharpness'])
            ok=np.isfinite(df.ra_psf.values)&np.isfinite(df.dec_psf.values); s=np.full(len(df),np.inf); s[ok]=sep_as(df.ra_psf.values[ok],df.dec_psf.values[ok],ra,dc); j=int(np.argmin(s))
            f=float(df.psf_flux.iloc[j]); fe=float(df.psf_flux_err.iloc[j])
            extra.append(dict(name='Gaia18ajn',source_id='4055930105240300288',prog='1054',exp=expid,filt=filt,mjd=float(row.mjd_mid),start=str(row.start),pra=ra,pdc=dc,pmflag='PM-UNKNOWN',covered=True,sep_as=float(s[j]),ra_psf=float(df.ra_psf.iloc[j]),dec_psf=float(df.dec_psf.iloc[j]),mag=31.4-2.5*np.log10(f) if f>0 else np.nan,mag_err=1.0857*fe/f if f>0 else np.nan,snr=f/fe if fe>0 else np.nan,det=found,x_psf=float(df.x_psf.iloc[j]),y_psf=float(df.y_psf.iloc[j]),is_extended=bool(df.is_extended.iloc[j]),sharpness=float(df.sharpness.iloc[j]),nsrc_10arcmin=int((s<600).sum())))
            log.append(f" nearest sep={float(s[j]):.2f}as mag={extra[-1]['mag']:.2f} snr={extra[-1]['snr']:.1f}")
        break
if extra:
    E=pd.DataFrame(extra); E.to_csv(f'{W}/roman_rows_18ajn_extra.csv',index=False)
    R=pd.read_csv(f'{W}/roman_rows.csv',dtype={'source_id':str}); pd.concat([R,E],ignore_index=True).to_csv(f'{W}/roman_rows.csv',index=False)
    log.append(f'appended {len(E)} extra rows')
open(f'{W}/checks_log.txt','a').write(chr(10).join(log)+chr(10)); print(chr(10).join(log))
