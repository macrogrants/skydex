import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import io, time
import numpy as np, pandas as pd, requests

UA = {"User-Agent": "sky-research-client/1.0 (public-data research; read-only)"}
URL = "https://simbad.harvard.edu/simbad/sim-tap/sync"

def cone(ra, dec, rad_arcsec):
    q = ("SELECT TOP 500 main_id, ra, dec, otype, rvz_redshift FROM basic WHERE "
         "CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', %.6f, %.6f, %.6f)) = 1" % (ra, dec, rad_arcsec / 3600.0))
    r = requests.post(URL, data=dict(REQUEST="doQuery", LANG="ADQL", FORMAT="csv", QUERY=q), headers=UA, timeout=180)
    if r.status_code != 200 or r.text.lstrip().startswith("<"):
        print("FAIL", ra, dec, r.status_code, r.text[:300], flush=True)
        return None
    return pd.read_csv(io.StringIO(r.text))

def sep(ra1, dec1, ra2, dec2):
    return np.hypot((ra1 - ra2) * np.cos(np.radians(dec1)), dec1 - dec2) * 3600.0

ctrl = cone(52.7347, -52.4720, 600)
print("CONTROL rows:", 0 if ctrl is None else len(ctrl), flush=True)
assert ctrl is not None and len(ctrl) > 100

F = pd.read_csv("work/muse_arcs/results/features_input.csv", dtype={"prog": str})
# FA3128-1 centre galaxy position for a second cone: bright galaxy at zoom NE of cross.
# Use strand centroid positions as given; plus FA3128-1 galaxy approx (+12" east, +10" north of cross):
extra = [dict(fid="FA3128-1gal", ra=52.73287 + 12 / (3600 * np.cos(np.radians(-52.47144))), dec=-52.47144 + 10 / 3600)]
rows = []
for _, r in F.iterrows():
    for tag, ra, dec in [(str(r.fid), float(r.ra), float(r.dec))]:
        d = cone(ra, dec, 60); time.sleep(0.3)
        if d is None or len(d) == 0:
            rows.append(dict(fid=tag, status="NOT CHECKED (TAP fail/empty)")); continue
        g = d[d.otype.astype(str).str.contains("G", case=False, na=False)]
        if len(g) == 0:
            rows.append(dict(fid=tag, status="ok", n_rows=len(d), note="no galaxy-like within 60arcsec")); continue
        s = sep(ra, dec, g.ra.values, g.dec.values); j = int(np.argmin(s))
        rows.append(dict(fid=tag, status="ok", n_rows=len(d), nearest_galaxy=str(g.main_id.values[j]),
                         nearest_otype=str(g.otype.values[j]), nearest_sep_arcsec=float(s[j]),
                         nearest_rvz=float(g.rvz_redshift.values[j]) if pd.notna(g.rvz_redshift.values[j]) else np.nan))
        print(rows[-1], flush=True)
for e in extra:
    d = cone(e["ra"], e["dec"], 60); time.sleep(0.3)
    if d is None or len(d) == 0:
        rows.append(dict(fid=e["fid"], status="NOT CHECKED (TAP fail/empty)")); continue
    g = d[d.otype.astype(str).str.contains("G", case=False, na=False)]
    if len(g) == 0:
        rows.append(dict(fid=e["fid"], status="ok", n_rows=len(d), note="no galaxy-like within 60arcsec")); continue
    s = sep(e["ra"], e["dec"], g.ra.values, g.dec.values); j = int(np.argmin(s))
    rows.append(dict(fid=e["fid"], status="ok", n_rows=len(d), nearest_galaxy=str(g.main_id.values[j]),
                     nearest_otype=str(g.otype.values[j]), nearest_sep_arcsec=float(s[j]),
                     nearest_rvz=float(g.rvz_redshift.values[j]) if pd.notna(g.rvz_redshift.values[j]) else np.nan))
    print(rows[-1], flush=True)
pd.DataFrame(rows).to_csv("work/muse_arcs/results/simbad_features.csv", index=False)
print("saved")
