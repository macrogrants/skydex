import os
for _v in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):
    os.environ[_v]='1'
import glob,re,numpy as np,pandas as pd
from matplotlib.path import Path
W='work/muse_gaiadr4alert'
def sep_as(ra1,dc1,ra2,dc2):
    ra1,dc1,ra2,dc2=map(np.deg2rad,[ra1,dc1,ra2,dc2]); c=np.sin(dc1)*np.sin(dc2)+np.cos(dc1)*np.cos(dc2)*np.cos(ra1-ra2)
    return np.rad2deg(np.arccos(np.clip(c,-1,1)))*3600
def prop(ra,dc,pmra,pmdec,ref_epoch,mjd):
    if not np.isfinite(pmra) or not np.isfinite(ref_epoch): return ra,dc,'PM-UNKNOWN'
    dt=(mjd-(57388.5+(float(ref_epoch)-2016.0)*365.25))/365.25
    return ra+float(pmra)*dt/3600/np.cos(np.deg2rad(dc)), dc+float(pmdec)*dt/3600,''
def parse_poly(s):
    nums=[float(x) for x in re.findall(r'-?\d+\.\d+(?:[eE][-+]?\d+)?',str(s))]
    return list(zip(nums[0::2],nums[1::2]))
def in_poly(ra,dc,poly): return Path(poly).contains_point((ra%360,dc))
def mag(f,e):
    if not np.isfinite(f) or f<=0: return np.nan,np.nan
    return 31.4-2.5*np.log10(f),(1.0857*e/f if np.isfinite(e) and f>0 else np.nan)
alerts=pd.read_csv(f'{W}/alerts_cones_raw.csv',dtype={'source_id':str,'name':str})
real=alerts[alerts.kind=='real'].drop_duplicates('name').sort_values('name')
shift=alerts[alerts.kind=='shift_p05dec'].drop_duplicates('name') if len(alerts) else alerts
print('real distinct',len(real),'shifted distinct',len(shift),flush=True)
print(real.groupby('prog').size().to_dict(),'shifted by prog',shift.groupby('prog').size().to_dict() if len(shift) else {},flush=True)
real.to_csv(f'{W}/alerts_real.csv',index=False); shift.to_csv(f'{W}/alerts_shifted.csv',index=False)
expos={p:pd.read_csv(f'data/index/exposures_{p}.csv') for p in ['1049','1062','1084','1018','1054']}
foot={}
for p in ['1049','1062','1084']:
    fp=f'work/transients/cat/{p}/footprints.csv'; foot[p]=pd.read_csv(fp) if os.path.exists(fp) else None
rows=[]; cov=[]
def nearest(df,pra,pdc):
    ra=df.ra_psf.values.astype(float); dc=df.dec_psf.values.astype(float)
    ok=np.isfinite(ra)&np.isfinite(dc)
    if 'ra' in df and (not ok.any() or ok.sum()<len(df)):
        ra2=df.ra.values.astype(float); dc2=df.dec.values.astype(float); ok2=np.isfinite(ra2)&np.isfinite(dc2)
        use2=ok2&~ok
        ra=np.where(use2,ra2,ra); dc=np.where(use2,dc2,dc); ok=ok|ok2
    s=np.full(len(df),np.inf); s[ok]=sep_as(ra[ok],dc[ok],pra,pdc); j=int(np.argmin(s))
    return j,float(s[j]),int((s<600).sum())
def add_row(a,e,pra,pdc,flag,covered,df):
    rec=dict(name=a['name'],source_id=str(a.source_id),prog=str(int(a.prog)),exp=str(e.exp),filt=str(e.filt).lower(),mjd=float(e.mjd_mid),start=str(e.start),pra=pra,pdc=pdc,pmflag=flag,covered=bool(covered) if covered is not None else None,sep_as=np.nan,ra_psf=np.nan,dec_psf=np.nan,mag=np.nan,mag_err=np.nan,snr=np.nan,det=np.nan,x_psf=np.nan,y_psf=np.nan,is_extended=np.nan,sharpness=np.nan,nsrc_10arcmin=0)
    if df is not None and len(df):
        j,sj,n10=nearest(df,pra,pdc); rec['nsrc_10arcmin']=n10
        if sj<30:
            m,me=mag(float(df.psf_flux.iloc[j]),float(df.psf_flux_err.iloc[j]))
            rec.update(sep_as=sj,ra_psf=float(df.ra_psf.iloc[j]) if np.isfinite(df.ra_psf.iloc[j]) else float(df.ra.iloc[j]),dec_psf=float(df.dec_psf.iloc[j]) if np.isfinite(df.dec_psf.iloc[j]) else float(df.dec.iloc[j]),mag=m,mag_err=me,snr=float(df.psf_flux.iloc[j]/df.psf_flux_err.iloc[j]) if df.psf_flux_err.iloc[j]>0 else np.nan,det=float(df.det.iloc[j]) if 'det' in df else np.nan,x_psf=float(df.x_psf.iloc[j]),y_psf=float(df.y_psf.iloc[j]),is_extended=bool(df.is_extended.iloc[j]),sharpness=float(df.sharpness.iloc[j]))
    rows.append(rec)
def process(a):
    prog=str(int(a.prog)); ra0,dc0=float(a.ra),float(a.dec)
    pmra=float(a.pmra) if pd.notna(a.pmra) else np.nan; pmdec=float(a.pmdec) if pd.notna(a.pmdec) else np.nan; refe=float(a.ref_epoch) if pd.notna(a.ref_epoch) else np.nan
    ex=expos[prog].copy(); ex['d']=sep_as(ex.ra_ref.values,ex.dec_ref.values,ra0,dc0)/3600
    cand=ex[ex.d<0.6].sort_values('mjd_mid'); ncover=0
    for _,e in cand.iterrows():
        expid=str(e.exp); filt=str(e.filt).lower(); pra,pdc,flag=prop(ra0,dc0,pmra,pmdec,refe,float(e.mjd_mid))
        covered=False; df=None
        if prog in ('1049','1062','1084') and foot.get(prog) is not None:
            f=foot[prog]; sub=f[f.iloc[:,0]==expid]
            covered=any(in_poly(pra,pdc,parse_poly(s)) for s in sub.s_region) if len(sub) else False
            if covered:
                fs=glob.glob(f'work/transients/cat/{prog}/{expid}_*.parquet')
                if fs: df=pd.read_parquet(fs[0],columns=['ra_psf','dec_psf','psf_flux','psf_flux_err','det','x_psf','y_psf','is_extended','sharpness'])
        elif prog=='1054':
            files=sorted(glob.glob(f'work/bulge/cat/{filt}/*{expid}*.npz'))
            keep=[]
            for fn in files:
                try:
                    z=np.load(fn); sr=str(z['s_region']) if 's_region' in z.files else ''
                    if sr and in_poly(pra,pdc,parse_poly(sr)): keep.append(fn)
                except Exception: pass
            covered=len(keep)>0
            if covered:
                parts=[]
                for fn in keep:
                    z=np.load(fn); parts.append(pd.DataFrame({k:z[k] for k in ['ra_psf','dec_psf','ra','dec','psf_flux','psf_flux_err','x_psf','y_psf','is_extended','sharpness']}))
                df=pd.concat(parts,ignore_index=True)
        elif prog=='1018':
            covered=None
        if covered: ncover+=1
        add_row(a,e,pra,pdc,flag,covered,df)
    if prog=='1018':
        pra,pdc,flag=prop(ra0,dc0,pmra,pmdec,refe,float(cand.mjd_mid.iloc[0]) if len(cand) else 61361.0)
        for fn in sorted(glob.glob('work/lmc/lc/*_ref.parquet')):
            df=pd.read_parquet(fn,columns=['ra','dec','psf_flux','psf_flux_err','x_psf','y_psf','is_extended','sharpness','refexp']).rename(columns={'ra':'ra_psf','dec':'dec_psf'})
            j,sj,n10=nearest(df,pra,pdc)
            if sj<30:
                e=pd.Series(dict(exp=str(df.refexp.iloc[j]),filt='F146',mjd_mid=np.nan,start=''))
                add_row(a,e,pra,pdc,flag,True,df.iloc[[j]])
    cov.append(dict(name=a['name'],prog=prog,n_exposures_near=len(cand),n_covered=ncover))
    print(a['name'],prog,'near',len(cand),'covered',ncover,flush=True)
for _,a in real.iterrows(): process(a)
R=pd.DataFrame(rows); R.to_csv(f'{W}/roman_rows.csv',index=False)
pd.DataFrame(cov).to_csv(f'{W}/roman_coverage.csv',index=False)
print('rows',len(R))
if len(R): print(R.groupby('name').apply(lambda g: pd.Series(dict(n_exp=len(g),n_cov=int((g.covered==True).sum()),best_sep=g.sep_as.min(),med_mag=g.mag.median())),include_groups=False).to_string())
