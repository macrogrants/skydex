import os
for _v in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):
    os.environ[_v]='1'
import numpy as np, pandas as pd
OUT='work/muse_gaiadr4sso/tracklets.csv'
rows=[]
def mjd_of_iso(s):
    t=pd.to_datetime(s, utc=True)
    return t.value/86400e9 + 40587.0
# primary: candidates_final
cf=pd.read_csv('work/movers/candidates/candidates_final.csv')
for _,r in cf.iterrows():
    rows.append(dict(id=r['id'], source='work/movers/candidates_final',
        prog=1049 if str(r['id']).startswith(('MOV-1049','CT1')) else 1020,
        ra_deg=float(r['ra']), dec_deg=float(r['dec']), mjd_utc=mjd_of_iso(r['utc_mid']),
        rateE_as_h=float(r['rateE']), rateN_as_h=float(r['rateN']),
        sig_rate_as_h=float(r['sig_rate']) if pd.notna(r.get('sig_rate')) else np.nan,
        grade=str(r.get('grade','')), sbident_closest=str(r.get('sbident_closest_rate',''))))
# secondary: WFI17 linear fit to astrometry.csv
w=pd.read_csv('skydex_repo/findings/code/roman-1049-wfi17-moving-source/astrometry.csv')
th=(pd.to_datetime(w['mid'],utc=True)-pd.to_datetime(w['mid'],utc=True).iloc[0]).dt.total_seconds().values/3600.0
ra0=w['ra'].iloc[0]
x=(w['ra'].values-ra0)*3600*np.cos(np.radians(w['dec'].values)); y=(w['dec'].values-w['dec'].iloc[0])*3600
cx=np.polyfit(th,x,1); cy=np.polyfit(th,y,1)
rx=x-np.polyval(cx,th); ry=y-np.polyval(cy,th); rms=float(np.sqrt(np.mean(rx**2+ry**2)))
tmid_h=float(np.median(th))
ra_mid=(ra0+np.polyval(cx,tmid_h)/3600/np.cos(np.radians(w['dec'].iloc[0])))
dec_mid=w['dec'].iloc[0]+np.polyval(cy,tmid_h)/3600
mjd_mid=mjd_of_iso(w['mid'].iloc[0])+tmid_h/24.0
span_h=float(th.max()-th.min())
rows.append(dict(id='WFI17-1049', source='skydex roman-1049-wfi17-moving-source', prog=1049,
    ra_deg=float(ra_mid), dec_deg=float(dec_mid), mjd_utc=float(mjd_mid),
    rateE_as_h=float(cx[0]), rateN_as_h=float(cy[0]),
    sig_rate_as_h=float(rms/max(span_h,1e-6)), grade='published', sbident_closest=''))
print('WFI17 fit rms_as',rms,'span_h',span_h,'rates',cx[0],cy[0])
# secondary: 1083 12 unlisted
c1083=pd.read_csv('skydex_repo/findings/code/roman-1083-12-unlisted-movers/catalog.csv')
for _,r in c1083.iterrows():
    rows.append(dict(id=str(r['obj_id']), source='skydex roman-1083-12-unlisted-movers', prog=1083,
        ra_deg=float(r['ra_ref_deg']), dec_deg=float(r['dec_ref_deg']), mjd_utc=float(r['mjd_ref_utc']),
        rateE_as_h=float(r['rate_ra_cosdec_arcsec_h']), rateN_as_h=float(r['rate_dec_arcsec_h']),
        sig_rate_as_h=float(r['fit_rms_arcsec'])/max(float(r['arc_h']),0.1), grade=str(r.get('tier','')),
        sbident_closest=str(r.get('sbident_nearest',''))))
df=pd.DataFrame(rows)
assert len(df)==41, len(df)
df.to_csv(OUT,index=False)
print(df.groupby(['prog','source']).size().to_string())
print(df.to_string())
