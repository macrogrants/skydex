import os, sys
os.environ["OMP_NUM_THREADS"]="1"; os.environ["OPENBLAS_NUM_THREADS"]="1"
os.environ["MKL_NUM_THREADS"]="1"; os.environ["NUMEXPR_NUM_THREADS"]="1"
sys.path.insert(0,"code/muse_eclipticwidebin")
import io, re, time, requests
import numpy as np, pandas as pd
from common import SUBFIELDS
W="work/muse_eclipticwidebin"; os.makedirs(W,exist_ok=True)
log=open(f"{W}/canary_log.txt","w")
def L(s):
    print(s,flush=True); log.write(s+"\n"); log.flush()
# --- own must-return canary: Proxima in DR4 (bulgewidebin precedent position) ---
EP="https://gea.esac.esa.int/tap-server/tap/sync"
UA={"User-Agent":"sky-eclipticwidebin/1.0"}
Q=chr(39)
adql=(f"SELECT TOP 50 source_id,ra,dec,pmra,pmdec FROM gaiadr4.gaia_source "
      f"WHERE CONTAINS(POINT({Q}ICRS{Q},ra,dec),CIRCLE({Q}ICRS{Q},217.408,-62.676,0.02))=1 "
      f"AND pmra IS NOT NULL AND SQRT(pmra*pmra+pmdec*pmdec)>1000")
canary_ok=False; canary_txt=""
for a in range(1,4):
    try:
        r=requests.get(EP,params={"REQUEST":"doQuery","LANG":"ADQL","FORMAT":"csv","QUERY":adql},headers=UA,timeout=180)
        L(f"Proxima canary attempt{a}: HTTP {r.status_code} len {len(r.text)}")
        if r.status_code==200 and r.text.strip() and "Temporarily unavailable" not in r.text[:200000]:
            canary_txt=r.text
            try:
                df=pd.read_csv(io.StringIO(canary_txt))
                if len(df) and float(np.hypot(df.pmra.iloc[0],df.pmdec.iloc[0]))>1000:
                    canary_ok=True
                    L(f"CANARY PASS rows={len(df)} pmra={df.pmra.iloc[0]:.2f} pmdec={df.pmdec.iloc[0]:.2f}")
                    break
                L("canary parse ok but no PMtot>1000 row")
            except Exception as e:
                L(f"canary parse fail {e!r}")
        else:
            L("canary attempt failed (non-200 or ESA temporarily unavailable page)")
    except Exception as e:
        L(f"canary attempt{a} FAIL {e!r}")
    if a<3: time.sleep(10 if a==1 else 30)
open(f"{W}/canary_proxima.csv","w").write(canary_txt)
# --- cache verification vs sibling summary_counts.txt ---
summ=open("work/muse_gaiadr4ecliptic/summary_counts.txt").read()
expect={}
for m in re.finditer(r"^\s*(\S+) dr4 gaia=(\d+)", summ, re.M):
    expect[m.group(1)]=int(m.group(2))
rows=[]; allok=canary_ok
for meta,cone_suffix,sample_suffix in SUBFIELDS:
    f=f"work/muse_gaiadr4ecliptic/gaia/dr4_{cone_suffix}.csv"
    try:
        d=pd.read_csv(f,usecols=["source_id"])
        n=len(d); ndup=int(d.source_id.duplicated().sum())
    except Exception as e:
        n=-1; ndup=-1; L(f"CACHE READ FAIL {f} {e!r}")
    exp=expect.get(meta,-9)
    ok=(n==exp)
    allok=allok and ok
    rows.append(dict(field=meta,cone_file=f,rows=n,expected=exp,match=ok,dup_within_file=ndup))
    L(f"CACHE {meta}: rows={n} expected={exp} match={ok} dup={ndup}")
pd.DataFrame(rows).to_csv(f"{W}/cache_check.csv",index=False)
cache_ok=all(r["match"] for r in rows)
status="PASS" if canary_ok else "UNAVAILABLE"
open(f"{W}/canary_status.txt","w").write(status+"\n")
L(f"CANARY_OK={canary_ok} CANARY_STATUS={status} CACHE_ALL_OK={cache_ok}")
log.close()
print("DONE00")
# Amendment A2: exit status gates on the cache verification (this search makes
# no new Gaia query; the canary status is recorded, not used to abort).
if not cache_ok:
    print("FAIL: cache check failed"); sys.exit(1)
