import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import io, time, subprocess, datetime, warnings
warnings.simplefilter("ignore")
import numpy as np, pandas as pd, requests, pathlib
OUT=pathlib.Path("work/muse_gaiadr4eclipticxp")
logf=open(OUT/"checks_log.txt","w")
def logmsg(s):
    line=f"{datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')} {s}"
    print(line,flush=True); logf.write(line+"\n"); logf.flush()
UA={"User-Agent":"sky-gaiadr4eclipticxp/1.0"}
def tap_post(url,q,timeout=120):
    for k in range(3):
        try:
            r=requests.post(url,data=dict(REQUEST="doQuery",LANG="ADQL",FORMAT="csv",QUERY=q),headers=UA,timeout=timeout)
            if r.status_code==200 and r.text.strip() and not r.text.lstrip().startswith("<"):
                return pd.read_csv(io.StringIO(r.text)),200
            logmsg(f"TAP {url} http{r.status_code} try{k}: {r.text[:150]!r}")
        except Exception as e:
            logmsg(f"TAP {url} err try{k}: {e!r}")
        time.sleep([2,8,20][k])
    return None,-1
U=pd.read_parquet(OUT/"classified_unique_dedupe.parquet")
sets={"claimed_nonoverlap":U[U.claimed_unusual&(~U.overlap_any_prior)],
      "strongHR_nonoverlap":U[U.hr_wd_candidate&(U.MG_plx>=10)&(U.gaia_bp_rp<=1.0)&(~U.overlap_any_prior)]}
try:
    PX=pd.read_csv(OUT/"pixel_verdicts.csv",dtype={"gaia_source_id":str}); sets["pixel_pass"]=PX[PX.pixel_pass==True]
except Exception: PX=pd.DataFrame(); sets["pixel_pass"]=PX
for name,df in sets.items():
    if df is None or not len(df): logmsg(f"skydex {name}: empty"); continue
    q=df[["ra","dec"]].copy(); q["sid"]=df.gaia_source_id.astype(str)
    q.to_csv(OUT/f"skydex_query_{name}.csv",index=False)
    cmd=[".venv/bin/python","code/skydex/match.py","--csv",str(OUT/f"skydex_query_{name}.csv"),"--ra-col","ra","--dec-col","dec","--id-col","sid","--radius","2","--out",str(OUT/f"skydex_matches_{name}.csv")]
    logmsg("SKYDEX "+" ".join(cmd))
    r=subprocess.run(cmd,capture_output=True,text=True)
    logmsg(f"skydex {name} n={len(df)} rc={r.returncode} out={r.stdout[-400:]!r} err={r.stderr[-400:]!r}")
# SIMBAD canary (Sirius field) then NED canary (Antennae)
SIM_URLS=["https://simbad.cfa.harvard.edu/simbad/sim-tap/sync","https://simbad.harvard.edu/simbad/sim-tap/sync"]
def simbad_cone(url,ra,dec,rad_as):
    q=("SELECT main_id, otype, ra, dec, DISTANCE(POINT('ICRS',ra,dec),POINT('ICRS',%.6f,%.6f))*3600 AS sep_arcsec FROM basic "
       "WHERE 1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',%.6f,%.6f,%.6f)) ORDER BY sep_arcsec"%(ra,dec,ra,dec,rad_as/3600.0))
    return tap_post(url,q,timeout=90)
s_ok=None
can,_=simbad_cone(SIM_URLS[0],101.287,-16.716,60)
if can is not None and len(can) and can.main_id.astype(str).str.contains("Sirius|alf CMa",regex=True).any():
    s_ok=SIM_URLS[0]; logmsg(f"SIMBAD CANARY PASS via {s_ok}: {can.main_id.tolist()[:3]}")
else:
    logmsg(f"SIMBAD canary via {SIM_URLS[0]}: {None if can is None else can.main_id.tolist()[:3]}")
    can2,_=simbad_cone(SIM_URLS[1],101.287,-16.716,60)
    if can2 is not None and len(can2) and can2.main_id.astype(str).str.contains("Sirius|alf CMa",regex=True).any():
        s_ok=SIM_URLS[1]; logmsg(f"SIMBAD CANARY PASS via {s_ok}")
    else: logmsg("SIMBAD CANARY FAIL => SIMBAD NOT CHECKED")
def ned_cone(ra,dec,rad_as):
    q="SELECT prefname, ra, dec, prefphytype, z FROM NEDTAP.objdir WHERE 1=CONTAINS(POINT('J2000',ra,dec),CIRCLE('J2000',%.6f,%.6f,%.6f))"%(ra,dec,rad_as/3600.0)
    return tap_post("https://ned.ipac.caltech.edu/tap",q,timeout=120)
ndf,_=ned_cone(180.48,-18.52,60)
n_ok= ndf is not None and len(ndf)>0
logmsg(f"NED CANARY {'PASS' if n_ok else 'FAIL'} rows={0 if ndf is None else len(ndf)} first={None if ndf is None or len(ndf)==0 else ndf.prefname.iloc[0]}")
rows=[]
PP=sets["pixel_pass"]
if PP is not None and len(PP):
    for r in PP.itertuples():
        out=dict(gaia_source_id=str(r.gaia_source_id),ra=float(r.ra),dec=float(r.dec))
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
        rows.append(out); logmsg(f"{out['gaia_source_id']} simbad_n={out['simbad_n']} ned_n={out['ned_n']}")
pd.DataFrame(rows,columns=["gaia_source_id","ra","dec","simbad_n","simbad_nearest","simbad_sep","ned_n","ned_nearest"]).to_csv(OUT/"simbad_ned_pixelpass.csv",index=False)
print("done checks")
