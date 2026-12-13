import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# DR4 gaia_source main cone + control cone (frozen RULES 2026-12-13T06:16Z). Canaries in 01 must have passed.
# Pagination: if cone COUNT>=480000 use frozen tile grid (spacing 0.30deg proj, radius 0.24deg), dedupe in 03.
import io, time, datetime, sys
import numpy as np, pandas as pd, requests
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),"..",".."))
RAW=os.path.join(ROOT,"work/muse_gaiadr4lmcpm/raw")
LOG=os.path.join(RAW,"query_log.txt")
TAP="https://gea.esac.esa.int/tap-server/tap/sync"
HDR={"User-Agent":"sky-gaiadr4lmcpm-measurement/1.0 public-data research read-only TAP"}
Q=chr(39)
def log(msg):
    line="["+datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")+"] "+msg
    print(line,flush=True)
    with open(LOG,"a") as f: f.write(line+"\n")
def tap(name,adql,tries=3,timeout=180):
    out=os.path.join(RAW,name+".csv")
    if os.path.exists(out):
        df=pd.read_csv(out); log(name+" cached reuse n=%d"%len(df)); return df,"CACHED"
    with open(os.path.join(RAW,name+".adql.txt"),"w") as f: f.write(adql+"\n")
    last="FAILED not attempted"
    for a in range(tries):
        try:
            r=requests.post(TAP,data=dict(REQUEST="doQuery",LANG="ADQL",FORMAT="csv",MAXREC="500000",QUERY=adql),headers=HDR,timeout=timeout)
            if r.status_code!=200 or r.text.lstrip().startswith("<"):
                last="FAILED HTTP %d bodyhead=%r"%(r.status_code,r.text[:300]); log(name+" :: "+last); time.sleep(3*(a+1)); continue
            df=pd.read_csv(io.StringIO(r.text)); df.to_csv(out,index=False)
            log("%s OK n=%d"%(name,len(df))); return df,"OK"
        except Exception as e:
            last="FAILED %s %s"%(type(e).__name__,e); log(name+" :: "+last); time.sleep(3*(a+1))
    log(name+" "+last); return None,last
COLS="source_id,ra,dec,ref_epoch,pmra,pmdec,pmra_error,pmdec_error,parallax,parallax_error,phot_g_mean_mag,phot_bp_mean_mag,phot_rp_mean_mag,bp_rp,ruwe,ra_error,dec_error"
RA0,DEC0=80.2826,-69.4822; COS0=np.cos(np.radians(DEC0))
def cone_adql(ra,dec,r):
    return "SELECT "+COLS+" FROM gaiadr4.gaia_source WHERE 1=CONTAINS(POINT("+Q+"ICRS"+Q+",ra,dec),CIRCLE("+Q+"ICRS"+Q+","+format(float(ra),".6f")+","+format(float(dec),".6f")+","+format(float(r),".6f")+"))"
def count_of(name):
    f=os.path.join(RAW,name+".csv")
    if not os.path.exists(f): return None
    d=pd.read_csv(f); return int(d.iloc[0,0]) if len(d) else None
def run_cone(prefix,ra_c,dec_c,count_name):
    n=count_of(count_name)
    log("%s count=%s prefix=%s"%(prefix,n,prefix))
    if n is not None and n>=480000:
        log("%s COUNT>=480000 -> frozen tile grid"%prefix)
        xs=np.arange(-0.60,0.601,0.30); ys=np.arange(-0.60,0.601,0.30)
        for iy,y in enumerate(ys):
            for ix,x in enumerate(xs):
                ra_t=ra_c+x/COS0; dec_t=dec_c+y
                nm="%s_tile_x%+d_y%+d"%(prefix,int(round(x*100)),int(round(y*100)))
                tap(nm,cone_adql(ra_t,dec_t,0.24))
    else:
        tap(prefix,cone_adql(ra_c,dec_c,0.65))
run_cone("dr4_main_cone",RA0,DEC0,"count_main065")
run_cone("dr4_control_cone",RA0,-68.1822,"count_control065")
log("DONE cone queries")
