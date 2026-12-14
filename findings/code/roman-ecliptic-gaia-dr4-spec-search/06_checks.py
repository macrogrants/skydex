import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# SIMBAD (canary-first, Harvard mirrors) + NED cones for pixel-pass novelty
# rows. Failures labelled NOT CHECKED per row, never uncatalogued.
# Pattern adapted from muse_gaiadr4eclipticxp/09_skydex_simbad_ned.py.
import io, time, datetime, warnings
warnings.simplefilter("ignore")
import numpy as np, pandas as pd, requests, pathlib
ROOT=pathlib.Path(__file__).resolve().parents[2]
W=ROOT/"work/muse_gaiadr4eclipticspec"
logf=open(W/"checks_log.txt","w")
def logmsg(s):
    line=f"{datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')} {s}"
    print(line,flush=True); logf.write(line+"\n"); logf.flush()
UA={"User-Agent":"sky-gaiadr4eclipticspec/1.0"}
def tap_post(url,q,timeout=120):
    for k in range(3):
        try:
            r=requests.post(url,data=dict(REQUEST="doQuery",LANG="ADQL",FORMAT="csv",QUERY=q),headers=UA,timeout=timeout)
            if r.status_code==200 and r.text.strip() and not r.text.lstrip().startswith("<"):
                return pd.read_csv(io.StringIO(r.text)),200
            logmsg(f"TAP {url} http{r.status_code} try{k}: {r.text[:120]!r}")
        except Exception as e:
            logmsg(f"TAP {url} err try{k}: {e!r}")
        time.sleep([2,8,20][k])
    return None,-1
SIM_URLS=["https://simbad.cfa.harvard.edu/simbad/sim-tap/sync","https://simbad.harvard.edu/simbad/sim-tap/sync"]
def simbad_cone(url,ra,dec,rad_as):
    q=("SELECT main_id, otype, ra, dec, DISTANCE(POINT('ICRS',ra,dec),POINT('ICRS',%.6f,%.6f))*3600 AS sep_arcsec FROM basic "
       "WHERE 1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',%.6f,%.6f,%.6f)) ORDER BY sep_arcsec"%(ra,dec,ra,dec,rad_as/3600.0))
    return tap_post(url,q,timeout=90)
s_ok=None
can,_=simbad_cone(SIM_URLS[0],101.287,-16.716,60)
if can is not None and len(can) and can.main_id.astype(str).str.contains("Sirius|alf CMa",regex=True).any():
    s_ok=SIM_URLS[0]; logmsg("SIMBAD CANARY PASS via "+s_ok)
else:
    can2,_=simbad_cone(SIM_URLS[1],101.287,-16.716,60)
    if can2 is not None and len(can2) and can2.main_id.astype(str).str.contains("Sirius|alf CMa",regex=True).any():
        s_ok=SIM_URLS[1]; logmsg("SIMBAD CANARY PASS via "+s_ok)
    else: logmsg("SIMBAD CANARY FAIL => SIMBAD NOT CHECKED")
def ned_cone(ra,dec,rad_as):
    q="SELECT prefname, ra, dec, prefphytype, z FROM NEDTAP.objdir WHERE 1=CONTAINS(POINT('J2000',ra,dec),CIRCLE('J2000',%.6f,%.6f,%.6f))"%(ra,dec,rad_as/3600.0)
    return tap_post("https://ned.ipac.caltech.edu/tap",q,timeout=120)
ndf,_=ned_cone(180.48,-18.52,60)
n_ok= ndf is not None and len(ndf)>0
logmsg(f"NED CANARY {'PASS' if n_ok else 'FAIL'} rows={0 if ndf is None else len(ndf)}")
rows=[]
PX=pd.read_csv(W/"pixel_verdicts.csv",dtype={"source_id":str}) if (W/"pixel_verdicts.csv").exists() else pd.DataFrame()
NOV=pd.read_csv(W/"novelty_candidates.csv",dtype={"source_id":str}) if (W/"novelty_candidates.csv").exists() else pd.DataFrame()
PP=PX[(PX.pixel_pass==True)&(PX.source_id.isin(set(NOV.source_id.astype(str))))] if len(PX) and len(NOV) else pd.DataFrame()
logmsg(f"pixel-pass novelty rows for external checks: {len(PP)}")
for r in PP.itertuples():
    out=dict(source_id=str(r.source_id),field=r.field,ra=float(r.ra),dec=float(r.dec),z=float(r.z) if pd.notna(r.z) else np.nan)
    if s_ok:
        d,_=simbad_cone(s_ok,out["ra"],out["dec"],10); time.sleep(0.6)
        if d is None: out.update(simbad_n=-1,simbad_nearest="NOT CHECKED",simbad_sep=np.nan)
        elif len(d)==0: out.update(simbad_n=0,simbad_nearest="none within 10as",simbad_sep=np.nan)
        else:
            d=d.sort_values("sep_arcsec"); out.update(simbad_n=len(d),simbad_nearest=f"{d.main_id.iloc[0]} ({d.otype.iloc[0]})",simbad_sep=float(d.sep_arcsec.iloc[0]))
    else: out.update(simbad_n=-1,simbad_nearest="NOT CHECKED (canary fail)",simbad_sep=np.nan)
    if n_ok:
        d,_=ned_cone(out["ra"],out["dec"],10); time.sleep(0.6)
        if d is None: out.update(ned_n=-1,ned_nearest="NOT CHECKED")
        elif len(d)==0: out.update(ned_n=0,ned_nearest="none within 10as")
        else: out.update(ned_n=len(d),ned_nearest=f"{d.prefname.iloc[0]} ({d.prefphytype.iloc[0]})")
    else: out.update(ned_n=-1,ned_nearest="NOT CHECKED (canary fail)")
    rows.append(out); logmsg(f"{out['source_id']} simbad_n={out['simbad_n']} ned_n={out['ned_n']}")
pd.DataFrame(rows,columns=["source_id","field","ra","dec","z","simbad_n","simbad_nearest","simbad_sep","ned_n","ned_nearest"]).to_csv(W/"simbad_ned_pixelpass.csv",index=False)
print("CHECKS_DONE",len(rows),flush=True)
