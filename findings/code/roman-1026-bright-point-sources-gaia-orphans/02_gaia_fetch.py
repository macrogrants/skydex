import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# Fresh Gaia DR3 + DR4 box queries (RULES frozen: footprint box padded
# 60as), ESA TAP, canary first (centre cone must return rows), <=1
# concurrent, ADQL + responses cached, attempts logged.
import io, time, datetime, pandas as pd, requests

OUT="work/muse_1026orphan"; GD=f"{OUT}/gaia"; os.makedirs(GD,exist_ok=True)
HDR={"User-Agent":"muse1026orphan/1.0 public-data read-only TAP"}
TAP="https://gea.esac.esa.int/tap-server/tap/sync"
LOG=open(f"{GD}/gaia_log.txt","a")
def lm(m):
    s="["+datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")+"] "+m
    print(s,flush=True); LOG.write(s+"\n"); LOG.flush()
def tap(name,adql,tries=3,timeout=300):
    open(f"{GD}/{name}.adql.txt","w").write(adql+"\n")
    last="not attempted"
    for a in range(tries):
        try:
            r=requests.post(TAP,data={"REQUEST":"doQuery","LANG":"ADQL","FORMAT":"csv","QUERY":adql},headers=HDR,timeout=timeout)
            if r.status_code!=200 or r.text.lstrip().startswith("<"):
                last=f"HTTP {r.status_code} head={r.text[:160]!r}"; lm(f"{name} att{a+1} {last}"); time.sleep(5); continue
            df=pd.read_csv(io.StringIO(r.text)) if r.text.strip() else pd.DataFrame()
            df.to_csv(f"{GD}/{name}.csv",index=False); lm(f"{name} OK n={len(df)}"); return df
        except Exception as e:
            last=f"{type(e).__name__}: {e}"; lm(f"{name} att{a+1} FAIL {last}"); time.sleep(5)
    lm(f"{name} UNAVAILABLE :: {last}"); return None

COLS="source_id, ra, dec, pmra, pmdec, phot_g_mean_mag, ref_epoch"
# canaries: 0.1 deg cone at field centre must return rows in each release
ok={}
for rel in ("gaiadr3","gaiadr4"):
    d=tap(f"{rel}_canary",f"SELECT TOP 5 {COLS} FROM {rel}.gaia_source WHERE 1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',282.25,38.333,0.1))")
    ok[rel]=bool(d is not None and len(d)>0)
    lm(f"{rel} CANARY pass={ok[rel]}")
# padded footprint box: RA 281.700-282.804, Dec 38.061-38.654, pad 60as=0.0167deg
ra0,ra1,dec0,dec1=281.700-0.022,282.804+0.022,38.061-0.017,38.654+0.017
for rel in ("gaiadr3","gaiadr4"):
    if not ok[rel]:
        lm(f"{rel} box NOT QUERIED (canary failed)"); continue
    tap(f"{rel}_box1026",f"SELECT {COLS} FROM {rel}.gaia_source WHERE ra>={ra0:.6f} AND ra<{ra1:.6f} AND dec>={dec0:.6f} AND dec<{dec1:.6f}")
lm("GAIA FETCH DONE canary="+str(ok))
