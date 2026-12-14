import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# DR4 retry after 503 canary failures in 02_gaia_fetch.py (logged there).
import io, time, datetime, pandas as pd, requests
OUT="work/muse_1026orphan"; GD=f"{OUT}/gaia"
HDR={"User-Agent":"muse1026orphan/1.0 public-data read-only TAP"}
TAP="https://gea.esac.esa.int/tap-server/tap/sync"
LOG=open(f"{GD}/gaia_log.txt","a")
def lm(m):
    s="["+datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")+"] "+m
    print(s,flush=True); LOG.write(s+"\n"); LOG.flush()
def tap(name,adql,tries=6,timeout=300):
    last="not attempted"
    for a in range(tries):
        try:
            r=requests.post(TAP,data={"REQUEST":"doQuery","LANG":"ADQL","FORMAT":"csv","QUERY":adql},headers=HDR,timeout=timeout)
            if r.status_code!=200 or r.text.lstrip().startswith("<"):
                last=f"HTTP {r.status_code}"; lm(f"{name} att{a+1} {last}"); time.sleep(20); continue
            df=pd.read_csv(io.StringIO(r.text)) if r.text.strip() else pd.DataFrame()
            df.to_csv(f"{GD}/{name}.csv",index=False); lm(f"{name} OK n={len(df)}"); return df
        except Exception as e:
            last=f"{type(e).__name__}: {e}"; lm(f"{name} att{a+1} FAIL {last}"); time.sleep(20)
    lm(f"{name} UNAVAILABLE :: {last}"); return None
COLS="source_id, ra, dec, pmra, pmdec, phot_g_mean_mag, ref_epoch"
d=tap("gaiadr4_canary_retry",f"SELECT TOP 5 {COLS} FROM gaiadr4.gaia_source WHERE 1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',282.25,38.333,0.1))")
if d is not None and len(d)>0:
    lm("gaiadr4 CANARY retry pass=True")
    ra0,ra1,dec0,dec1=281.700-0.022,282.804+0.022,38.061-0.017,38.654+0.017
    tap("gaiadr4_box1026",f"SELECT {COLS} FROM gaiadr4.gaia_source WHERE ra>={ra0:.6f} AND ra<{ra1:.6f} AND dec>={dec0:.6f} AND dec<{dec1:.6f}")
else:
    lm("gaiadr4 CANARY retry pass=False; DR4 box NOT QUERIED; DR4 recorded NOT CHECKED")
