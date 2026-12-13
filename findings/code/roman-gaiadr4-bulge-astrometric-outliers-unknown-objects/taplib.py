import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import io, time, requests, pandas as pd
EP = "https://gea.esac.esa.int/tap-server/tap/sync"
UA = {"User-Agent": "sky-gaiadr4bulgepm/1.0"}
TABLE = "gaiadr4.gaia_source"
COLS = ["source_id","ra","dec","parallax","parallax_error","pmra","pmra_error","pmdec","pmdec_error",
        "ref_epoch","phot_g_mean_mag","phot_bp_mean_mag","phot_rp_mean_mag","ruwe","ra_error","dec_error",
        "astrometric_excess_noise","astrometric_params","visibility_periods_used","random_index"]
COLS_SQL = ",".join(COLS)
def query(adql, label, timeout=180, tries=3, logf=None):
    last = None
    for a in range(1, tries + 1):
        try:
            r = requests.get(EP, params={"REQUEST":"doQuery","LANG":"ADQL","FORMAT":"csv","QUERY":adql},
                             headers=UA, timeout=timeout)
            msg = f"{label} attempt{a}: HTTP {r.status_code} len {len(r.text)}"
            print(msg, flush=True)
            if logf: logf.write(msg + "\n"); logf.flush()
            if r.status_code == 200 and len(r.text.strip()) > 0 and "QUERY_STATUS" not in r.text[:300]:
                return r.text
            last = f"HTTP {r.status_code} head {r.text[:200]!r}"
        except Exception as e:
            last = f"FAIL {e!r}"
            msg = f"{label} attempt{a}: {last}"
            print(msg, flush=True)
            if logf: logf.write(msg + "\n"); logf.flush()
        if a < tries: time.sleep(10 if a == 1 else 30)
    msg = f"{label}: FAILED :: {last}"
    print(msg, flush=True)
    if logf: logf.write(msg + "\n"); logf.flush()
    return None
def parse(txt):
    if txt is None: return None
    try: return pd.read_csv(io.StringIO(txt))
    except Exception as e:
        print(f"parse fail {e!r} head={txt[:200]!r}", flush=True); return None
