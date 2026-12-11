"""Build the Skydex submission files (ADES PSV, orbits.json, obs table) from data/skydex_prep.pkl."""
import sys,json,os; import numpy as np,pandas as pd
from astropy.time import Time
ID='rubin-alerce-cap25a'; OUT=f'submission/skydex/findings/code/{ID}'; os.makedirs(OUT,exist_ok=True)
P=pd.read_pickle('data/skydex_prep.pkl'); FULL=pd.read_csv('data/skydex_det_full.csv').drop_duplicates(['oid','mjd'])[['oid','mjd','measurement_id','raerr','decerr','psffluxerr','visit']]
BAND={0:'Lu',1:'Lg',2:'Lr',3:'Li',4:'Lz',5:'Ly'}
HDR="""# version=2022
# observatory
! mpcCode X05
! name Vera C. Rubin Observatory
# submitter
! name A. C. Yazici
# observers
! name Vera C. Rubin Observatory LSST Operations Team
# measurers
! name Vera C. Rubin Observatory Alert Production Pipeline
# telescope
! name Simonyi Survey Telescope
! design Reflector
! aperture 8.4
! fRatio 1.23
! detector CCD
# comment
! line Public Rubin DIA alert detections served by the ALeRCE TAP service, linked as {name}.
! line obsSubID is the Rubin diaSource id (ALeRCE measurement_id).
! line Times are UTC, converted from the alert TAI midpoint (-37 s).
! line ra, dec are the alert values to 9 decimals.
! line rmsRA = raErr*cos(dec), rmsDec = decErr, from the alert, in arcsec.
! line mag = 31.4 - 2.5 log10(psfFlux/nJy); rmsMag = 1.0857*psfFluxErr/psfFlux.
! line logSNR is log10 of the alert snr.
! line Posted for Skydex review only. Not submitted to the MPC.
"""
orb={}
for name,(d,el) in P.items():
    n0=len(d); d=d.merge(FULL,on=['oid','mjd'],how='left'); assert len(d)==n0 and d.measurement_id.notna().all()
    d['rmsra']=d.raerr*3600*np.cos(np.radians(d.dec)); d['rmsdec']=d.decerr*3600; miss=d.rmsra.isna()|d.rmsdec.isna(); extra=''
    if miss.any():   # the alert gives no centroid error for these; use the largest error among the object's other detections and say so
        fill=max(d.rmsra.max(),d.rmsdec.max()); d.loc[miss,['rmsra','rmsdec']]=fill
        for m in d.measurement_id[miss]: extra+=f"! line obsSubID {int(m)} has no alert position error;\n! line its rmsRA and rmsDec are set to {fill:.4f}, the largest among the other detections.\n"
    with open(f'{OUT}/{name}_X05_Rubin.ades.psv','w') as f:
        f.write(HDR.format(name=name)+extra+'\n')
        f.write('permID |provID |trkSub  |obsSubID           |mode|stn |obsTime                 |ra           |dec          |rmsRA |rmsDec|astCat |mag   |rmsMag|band|photCat |logSNR|notes\n')
        for r in d.itertuples():
            t=Time(r.utc,format='mjd').isot+'Z'
            f.write(f"       |       |{name:<8}|{int(r.measurement_id):<19d}| CCD|X05 |{t}|{r.ra:13.9f}|{r.dec:+13.9f}|{r.rmsra:6.4f}|{r.rmsdec:6.4f}|Gaia3  |{r.mag:6.3f}|{1.0857*r.psffluxerr/r.psfflux:6.3f}|{BAND[int(r.band)]:>4}|LSST2502|{np.log10(max(r.snr,1)):6.3f}|     \n")
    orb[name]={k:round(float(v),6) for k,v in el.items()}
    orb[name].update(n_obs=len(d),n_nights=int(d.night.nunique()),arc_days=round(float(d.utc.max()-d.utc.min()),3),first_ra=round(float(d.ra[0]),6),first_dec=round(float(d.dec[0]),6),first_mjd_utc=round(float(d.utc[0]),6),
        jd=[round(float(x)+2400000.5,6) for x in d.utc], median_mag={BAND[int(b)][1]:round(float(g.mag.median()),2) for b,g in d.groupby('band')},max_resid_arcsec=round(float(d.res.max()),3))
json.dump(orb,open(f'{OUT}/orbits.json','w'),indent=1)
for n,o in orb.items(): print(n,{k:v for k,v in o.items() if k!='jd'}); 
nights=lambda n:sorted({round(j) for j in orb[n]['jd']})
print(len(orb['CAP25A']['jd']),orb['CAP25A']['jd'])
