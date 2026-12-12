import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import io, time, warnings
warnings.simplefilter("ignore")
import pandas as pd, numpy as np, requests

UA = {"User-Agent": "sky-research-client/1.0 (public-data research; read-only)"}
URL = "https://simbad.harvard.edu/simbad/sim-tap/sync"

def cone(ra, dec, rad_arcsec):
    q = ("SELECT TOP 500 main_id, ra, dec, otype FROM basic WHERE "
         "CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', %.6f, %.6f, %.6f)) = 1" % (ra, dec, rad_arcsec / 3600.0))
    r = requests.post(URL, data=dict(REQUEST="doQuery", LANG="ADQL", FORMAT="csv", QUERY=q), headers=UA, timeout=180)
    if r.status_code != 200 or r.text.lstrip().startswith("<"):
        return None
    return pd.read_csv(io.StringIO(r.text))

def sep(ra1, dec1, ra2, dec2):
    return np.hypot((ra1 - ra2) * np.cos(np.radians(dec1)), dec1 - dec2) * 3600.0

# must-return control: Abell 3128 cone
ctrl = cone(52.725, -52.39, 600)
print("CONTROL Abell3128 cone rows:", 0 if ctrl is None else len(ctrl), flush=True)
assert ctrl is not None and len(ctrl) > 0

S = pd.read_csv("work/muse_jellyfish/results/recheck_shortlist.csv", dtype={"prog": str})
rows = []
for _, r in S.iterrows():
    d = cone(float(r.ra), float(r.dec), 60)
    time.sleep(0.3)
    if d is None:
        rows.append(dict(passer_id=int(r.passer_id), ra=r.ra, dec=r.dec, status="NOT CHECKED (TAP fail)"))
        continue
    g = d[d.otype.astype(str).str.contains("G", case=False, na=False)]
    if len(g) == 0:
        rows.append(dict(passer_id=int(r.passer_id), ra=r.ra, dec=r.dec, status="no galaxy-like within 60arcsec",
                         n_rows=len(d)))
        continue
    s = sep(float(r.ra), float(r.dec), g.ra.values, g.dec.values)
    j = int(np.argmin(s))
    rows.append(dict(passer_id=int(r.passer_id), ra=r.ra, dec=r.dec, status="ok", n_rows=len(d),
                     nearest_galaxy=str(g.main_id.values[j]), nearest_otype=str(g.otype.values[j]),
                     nearest_sep_arcsec=float(s[j])))
    print(int(r.passer_id), rows[-1], flush=True)
pd.DataFrame(rows).to_csv("work/muse_jellyfish/results/simbad_shortlist.csv", index=False)
print("saved simbad_shortlist.csv")
