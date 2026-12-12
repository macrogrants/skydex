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
        print("FAIL", ra, dec, r.status_code, r.text[:200], flush=True)
        return None
    return pd.read_csv(io.StringIO(r.text))

def sep(ra1, dec1, ra2, dec2):
    return np.hypot((ra1 - ra2) * np.cos(np.radians(dec1)), dec1 - dec2) * 3600.0

# must-return control: Abell 3128 cone 600" at frozen centre
ctrl = cone(52.7347, -52.4720, 600)
print("CONTROL rows:", 0 if ctrl is None else len(ctrl), flush=True)
assert ctrl is not None and len(ctrl) > 100
ctrl.to_csv("work/muse_arcs/results/simbad_control_abell3128_600.csv", index=False)
# member-redshift median for AMA2011 a3128 galaxies in the cone (adopted distance for Abell 3128)
mem = ctrl[ctrl.main_id.astype(str).str.contains("AMA2011", na=False)]
print("AMA2011 members in cone:", len(mem), "rvz median:", float(mem.rvz_redshift.median()) if len(mem) else None,
      "range:", (float(mem.rvz_redshift.min()), float(mem.rvz_redshift.max())) if len(mem) else None, flush=True)

C = pd.read_csv("work/muse_jellyfish/results/clusters_frozen.csv", dtype={"prog": str})
rows = []
for _, r in C.iterrows():
    d = cone(float(r.ra), float(r.dec), 180)
    time.sleep(0.3)
    if d is None or len(d) == 0:
        rows.append(dict(cluster_id=r.cluster_id, status="NOT CHECKED (TAP fail/empty)")); continue
    g = d[d.otype.astype(str).str.contains("ClG", na=False)]
    if len(g) == 0:
        rows.append(dict(cluster_id=r.cluster_id, status="no ClG within 180arcsec", n_rows=len(d))); continue
    s = sep(float(r.ra), float(r.dec), g.ra.values, g.dec.values)
    j = int(np.argmin(s))
    rows.append(dict(cluster_id=r.cluster_id, status="ok", n_rows=len(d), n_clg=len(g),
                     nearest_clg=str(g.main_id.values[j]), nearest_clg_sep_arcsec=float(s[j]),
                     nearest_clg_ra=float(g.ra.values[j]), nearest_clg_dec=float(g.dec.values[j]),
                     nearest_clg_rvz=float(g.rvz_redshift.values[j]) if pd.notna(g.rvz_redshift.values[j]) else np.nan,
                     med_clg_rvz=float(g.rvz_redshift.median()) if g.rvz_redshift.notna().any() else np.nan))
    print(rows[-1], flush=True)
pd.DataFrame(rows).to_csv("work/muse_arcs/results/simbad_clusters_180.csv", index=False)
print("saved")
