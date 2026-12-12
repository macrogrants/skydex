#!/usr/bin/env python
"""Step 2c: further published variable-star tables around M13 (VizieR ASU cone, 45 arcmin), saved locally
for the final cross-match.  Read-only, generic client name, no identifying information.  Every query is
logged (UTC, status, rows) in work/m13/ext/query_log.txt; a failure is recorded as FAILED, never as "none".
Each table is then re-queried with a 5 arcsec cone at the position of one of its own rows (positive
control of the small-cone path used for candidates).
"""
import os, sys, io, time, datetime
import pandas as pd, requests
sys.path.insert(0, os.path.dirname(__file__))
from common import *
EXT = os.path.join(WORK, "ext")
HDR = {"User-Agent": "python-requests"}
VIZ = ["https://vizier.idia.ac.za/viz-bin/asu-tsv", "https://vizier.cfa.harvard.edu/viz-bin/asu-tsv", "https://vizier.cds.unistra.fr/viz-bin/asu-tsv"]
TABLES = {"ztf_chen2020": "J/ApJS/249/18/table2", "atlas_heinze2018": "J/AJ/156/241/table4", "kopacki2003": "J/A+A/398/541",
          "gaia_vclassre": "I/358/vclassre", "gaia_varisum": "I/358/varisum", "ps1_rrl_sesar2017": "J/AJ/153/204", "asassn_var": "II/366/catalog",
          "vsx": "B/vsx/vsx", "deras2019": "J/MNRAS/486/2791", "ztf_suspected_ofek2020": "J/MNRAS/499/5782", "catalina_drake2014": "J/ApJS/213/9/table3",
          "gcvs": "B/gcvs/gcvs_cat", "csc2": "IX/57/csc2master", "4xmm_dr13": "IX/69/xmm4d13s"}


def log(what, status):
    with open(os.path.join(EXT, "query_log.txt"), "a") as f:
        f.write(f"{datetime.datetime.utcnow().strftime('%Y-%m-%dT%H:%M:%SZ')}\t{what}\t{status}\n")
    print(what, "|", status, flush=True)


def cone(src, ra, dec, rad_arcmin, nmax=20000):
    last = "FAILED"
    for base in VIZ:
        try:
            r = requests.get(base, params={"-source": src, "-c": f"{ra:.6f} {dec:+.6f}", "-c.rm": f"{rad_arcmin:.4f}", "-out.max": str(nmax), "-out.all": "1"}, headers=HDR, timeout=90)
            if r.status_code != 200: last = f"FAILED: HTTP {r.status_code} at {base.split('/')[2]}"; continue
            lines = [l for l in r.text.splitlines() if l and not l.startswith("#")]
            if "No table" in r.text or "not found" in r.text.lower()[:2000] and len(lines) < 3: return None, f"FAILED: table not served by {base.split('/')[2]}"
            if len(lines) < 3: return pd.DataFrame(), f"OK (0 rows) at {base.split('/')[2]}"
            df = pd.read_csv(io.StringIO("\n".join([lines[0]] + lines[3:])), sep="\t", dtype=str)
            return df, f"OK ({len(df)} rows) at {base.split('/')[2]}"
        except Exception as e:      # noqa
            last = f"FAILED: {e!r}"[:200]
    return None, last


if __name__ == "__main__":
    for name, src in TABLES.items():
        df, st = cone(src, M13_RA, M13_DEC, 45.0)
        log(f"VizieR {src} cone 45 arcmin on M13", st)
        if df is None: continue
        df.to_csv(os.path.join(EXT, f"viz_{name}.csv"), index=False)
        if len(df):
            rac = [c for c in df.columns if c.startswith("RA")][0]; dec = [c for c in df.columns if c.startswith("DE")][0]
            row = df.iloc[len(df) // 2]
            try:
                ra0, de0 = float(row[rac]), float(row[dec])
            except Exception:
                from astropy.coordinates import SkyCoord; import astropy.units as u
                c = SkyCoord(row[rac], row[dec], unit=(u.hourangle, u.deg)); ra0, de0 = c.ra.deg, c.dec.deg
            d2, st2 = cone(src, ra0, de0, 5.0 / 60)
            log(f"VizieR {src} positive control: 5 arcsec cone on one of its own rows", st2 + ("; CONTROL PASSED" if d2 is not None and len(d2) >= 1 else "; CONTROL FAILED"))
        time.sleep(1)
