"""Fetch the NOIRLab Source Catalog DR2 (DECam) measurements of PHL 1494 from the public NOIRLab Data Lab TAP service (no login). Writes raw/nsc_meas_<id>.csv.
Neighbouring stars of the same exposures were fetched with the same service (cone of 0.12 deg, class_star > 0.5, variable10sig = 0, magerr_auto < 0.03) for the zero points.
Usage: uv run --with pandas --with requests python nsc_fetch.py   (needs network; mkdir -p raw/wd first)"""
import requests, pandas as pd, io, time
ra,de=48.950407,-16.755791
def tap(q,tries=3):
    for i in range(tries):
        try:
            r=requests.post('https://datalab.noirlab.edu/tap/sync',data={'REQUEST':'doQuery','LANG':'ADQL','FORMAT':'csv','QUERY':q},headers={'User-Agent':'generic-astro-client/1.0'},timeout=300)
            if r.text.lstrip().startswith('<') or r.status_code!=200: print('err',r.status_code,r.text[:300]); time.sleep(20*(i+1)); continue
            return pd.read_csv(io.StringIO(r.text))
        except Exception as e: print('exc',e); time.sleep(20*(i+1))
    return None
o=tap(f"SELECT id,ra,dec,ndet,class_star,gmag,rmag,imag,zmag,umag,ymag,variable10sig FROM nsc_dr2.object WHERE ra BETWEEN {ra-0.0008} AND {ra+0.0008} AND dec BETWEEN {de-0.0008} AND {de+0.0008}")
print(o)
if o is not None and len(o):
    for oid in o.id:
        m=tap(f"SELECT m.exposure,m.filter,m.mjd,m.mag_auto,m.magerr_auto,m.flags,m.fwhm,m.class_star,m.ccdnum,m.x,m.y FROM nsc_dr2.meas m WHERE m.objectid='{oid}'")
        print(m)
        if m is not None and len(m):
            e=tap("SELECT exposure,filter,exptime,airmass,fwhm,zpterm,instrument,dateobs FROM nsc_dr2.exposure WHERE exposure IN (%s)"%",".join("'%s'"%x for x in m.exposure.unique()))
            m=m.merge(e,on='exposure',suffixes=('','_e'),how='left'); m.sort_values('mjd').to_csv(f'raw/nsc_meas_{oid}.csv',index=False)
            print(m.sort_values('mjd').to_string())
