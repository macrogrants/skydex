"""Channel A step 2: download the parent Gaia DR3 sample and the AllWISE sources for the query cells.
usage: a04_download.py gaia|wise [nthreads]   (resumable; one file per cell in work/dyson/chanA/{gaia,wise}/)
Gaia: ESA archive TAP (sync, one cell at a time). AllWISE: IRSA TAP (sync). Requests are logged to queries_A.log.
Cells are 2 deg x 1 deg in RA/Dec (fixed grid); the query is a polygon padded by 0.03 deg plus an exact BETWEEN filter."""
import sys, os, io, time, datetime, requests, pandas as pd, numpy as np
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, "code/dyson"); from a_lib import OUT, UA
what = sys.argv[1]; nth = int(sys.argv[2]) if len(sys.argv) > 2 else 2
os.makedirs(OUT + "/" + what, exist_ok=True); LOG = OUT + "/queries_A.log"
cells = pd.read_csv(OUT + "/query_cells.csv")[["ra0", "dec0"]].drop_duplicates()
if len(sys.argv) > 3: cells = pd.read_csv(sys.argv[3])[["ra0", "dec0"]].drop_duplicates()
GCOL = "source_id,ra,dec,pmra,pmdec,parallax,parallax_over_error,phot_g_mean_mag,bp_rp,phot_bp_mean_mag,phot_rp_mean_mag,ruwe,phot_variable_flag,teff_gspphot,ag_gspphot,non_single_star"
WCOL = ("designation,ra,dec,sigra,sigdec,w1mpro,w1sigmpro,w1snr,w1rchi2,w2mpro,w2sigmpro,w2snr,w2rchi2,w3mpro,w3sigmpro,w3snr,w3rchi2,w4mpro,w4sigmpro,w4snr,w4rchi2,"
        "w1flux,w1sigflux,w2flux,w2sigflux,w3flux,w3sigflux,w4flux,w4sigflux,nb,na,w1sat,w2sat,w3sat,w4sat,cc_flags,ext_flg,var_flg,ph_qual,rchi2,"
        "w3mjdmean,tmass_key,r_2mass,n_2mass,j_m_2mass,j_msig_2mass,h_m_2mass,h_msig_2mass,k_m_2mass,k_msig_2mass")
def poly(a, d, pad=0.03):
    a0, a1, d0, d1 = a - pad / max(np.cos(np.radians(d + 1)), 0.05), a + 2 + pad / max(np.cos(np.radians(d + 1)), 0.05), d - pad, d + 1 + pad
    mid = (a0 + a1) / 2   # extra vertices at mid RA keep great-circle sag small
    return "POLYGON('ICRS',%.5f,%.5f,%.5f,%.5f,%.5f,%.5f,%.5f,%.5f,%.5f,%.5f,%.5f,%.5f)" % (a0, d0, mid, d0, a1, d0, a1, d1, mid, d1, a0, d1)
def one(c):
    a, d = int(c[0]), int(c[1]); fn = "%s/%s/cell_%03d_%+03d.csv" % (OUT, what, a, d)
    if os.path.exists(fn): return 0
    if what == "gaia":
        url = "https://gea.esac.esa.int/tap-server/tap/sync"
        q = "SELECT %s FROM gaiadr3.gaia_source WHERE 1=CONTAINS(POINT('ICRS',ra,dec),%s) AND ra>=%d AND ra<%d AND dec>=%d AND dec<%d AND parallax_over_error>5" % (GCOL, poly(a, d), a, a + 2, d, d + 1)
        data = dict(REQUEST="doQuery", LANG="ADQL", FORMAT="csv", QUERY=q)
    else:
        url = "https://irsa.ipac.caltech.edu/TAP/sync"
        q = "SELECT %s FROM allwise_p3as_psd WHERE CONTAINS(POINT('ICRS',ra,dec),%s)=1 AND ra>=%d AND ra<%d AND dec>=%d AND dec<%d AND (w1snr>=5 OR w3snr>=3 OR w4snr>=3)" % (WCOL, poly(a, d), a, a + 2, d, d + 1)
        data = dict(FORMAT="csv", QUERY=q)
    for att in range(4):
        t0 = time.time()
        try:
            r = requests.post(url, data=data, headers=UA, timeout=900); st = r.status_code; txt = r.text
            ok = st == 200 and txt.split("\n", 1)[0].startswith(("source_id", "designation"))
        except Exception as e:
            st = "EXC " + type(e).__name__; txt = ""; ok = False
        with open(LOG, "a") as f: f.write("%s | %s cell %d %+d | POST | %s | %s | %s | %d | %.1f | %d\n" % (datetime.datetime.utcnow().isoformat(timespec="seconds"), what, a, d, url, q[:60] + "..." + q[-110:], st, len(txt), time.time() - t0, att + 1))
        if ok:
            n = txt.count("\n") - 1
            if what == "gaia" and n >= 2999999: print("WARNING row limit", a, d)
            open(fn + ".part", "w").write(txt); os.replace(fn + ".part", fn); return n
        time.sleep(5 * (att + 1))
    print("FAILED", what, a, d, st); return -1
with ThreadPoolExecutor(nth) as ex: res = list(ex.map(one, cells.values.tolist()))
print(what, "cells", len(cells), "rows fetched now", sum(r for r in res if r > 0), "failed", sum(1 for r in res if r < 0))
