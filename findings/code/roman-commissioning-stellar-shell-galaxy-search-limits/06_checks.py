"""Known-object checks for shell candidates: SIMBAD Harvard TAP (control NGC 3923,
a known shell galaxy, must return it) + Skydex match.py cones. Dates recorded.
usage: 06_checks.py SG-... ...   (if no codes, uses classifications.csv shell_candidate rows)"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import io, sys, time, subprocess, datetime
import numpy as np, pandas as pd, requests

UA = {"User-Agent": "sky-research-client/1.0 (public-data research; read-only)"}
URL = "https://simbad.harvard.edu/simbad/sim-tap/sync"
TODAY = datetime.date.today().isoformat()

def cone(ra, dec, rad_arcsec):
    q = ("SELECT TOP 500 main_id, ra, dec, otype, rvz_redshift FROM basic WHERE "
         "CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', %.6f, %.6f, %.6f)) = 1" % (ra, dec, rad_arcsec / 3600.0))
    try:
        r = requests.post(URL, data=dict(REQUEST="doQuery", LANG="ADQL", FORMAT="csv", QUERY=q), headers=UA, timeout=180)
    except Exception as e:
        print("FAIL exc", repr(e)[:200]); return None
    if r.status_code != 200 or r.text.lstrip().startswith("<"):
        print("FAIL", ra, dec, r.status_code, r.text[:300], flush=True); return None
    try:
        return pd.read_csv(io.StringIO(r.text))
    except Exception as e:
        print("FAIL parse", repr(e)[:200]); return None

def sep(ra1, dec1, ra2, dec2):
    return np.hypot((ra1 - ra2) * np.cos(np.radians(dec1)), dec1 - dec2) * 3600.0

# must-return control: NGC 3923 shell galaxy 11:51:01.6 -28:48:25 (J2000)
ctrl = cone(177.7567, -28.8070, 120)
ctrl_ok = ctrl is not None and len(ctrl) > 0 and ctrl.main_id.astype(str).str.contains("NGC 3923", case=False).any()
print("CONTROL NGC3923 ok:", bool(ctrl_ok), "rows:", 0 if ctrl is None else len(ctrl), flush=True)

T = pd.read_csv("work/muse_shellgal/targets.csv")
if len(sys.argv) > 1:
    codes = sys.argv[1:]
else:
    C = pd.read_csv("work/muse_shellgal/classifications.csv")
    codes = C[C["class"] == "shell_candidate"].code.tolist()
print("candidates:", codes)
rows = []
for code in codes:
    t = T[T.code == code]
    if len(t) == 0:
        rows.append(dict(code=code, status="NOT IN TARGETS")); continue
    r = t.iloc[0]; ra, dec = float(r.ra), float(r.dec)
    d = cone(ra, dec, 60); time.sleep(0.3)
    sim = dict(simbad_status="not checked (no SIMBAD control)", simbad_nearest="", simbad_sep=np.nan, simbad_otype="", simbad_rvz=np.nan, simbad_n=0)
    if ctrl_ok and d is not None and len(d) > 0:
        g = d[d.otype.astype(str).str.contains("G", case=False, na=False)]
        sim["simbad_n"] = len(d)
        if len(g):
            s = sep(ra, dec, g.ra.values, g.dec.values); j = int(np.argmin(s))
            sim.update(simbad_status="ok", simbad_nearest=str(g.main_id.values[j]), simbad_sep=float(s[j]),
                       simbad_otype=str(g.otype.values[j]),
                       simbad_rvz=float(g.rvz_redshift.values[j]) if pd.notna(g.rvz_redshift.values[j]) else np.nan)
        else:
            sim.update(simbad_status="ok-no-galaxy-like")
    out = subprocess.run([".venv/bin/python", "code/skydex/match.py", str(ra), str(dec), "10"],
                         capture_output=True, text=True)
    sky = (out.stdout + out.stderr).strip().replace("\n", " | ")[:500]
    rows.append(dict(code=code, ra=ra, dec=dec, date_checked=TODAY, simbad_control_ngc3923_ok=bool(ctrl_ok), skydex_match10=sky, **sim))
    print(rows[-1], flush=True)
pd.DataFrame(rows).to_csv("work/muse_shellgal/candidate_checks.csv", index=False)
print("saved candidate_checks.csv")
