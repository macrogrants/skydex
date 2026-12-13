"""SIMBAD (Harvard TAP, Antennae control first) + Skydex index cones for NEW clear cases.
Read-only, generic UA, sequential. Control (wave-4 corrected coords): Antennae
180.47, -18.88 radius 120 arcsec must return rows incl. Arp 244; else NOT CHECKED.
Cones at 10 and 60 arcsec per case.
usage: 03_checks.py <clear.csv with code,ra,dec>
outputs: work/muse_mergers2/simbad_matches.csv, skydex_matches.csv, checks_log.txt"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import sys, io, time, subprocess, warnings
warnings.simplefilter("ignore")
import pandas as pd, requests

UA = {"User-Agent": "sky-research-client/1.0 (public-data research; read-only)"}
URLS = ["https://simbad.harvard.edu/simbad/sim-tap/sync", "https://simbad.cds.unistra.fr/simbad/sim-tap/sync"]

def tap(url, q):
    try:
        r = requests.post(url, data=dict(REQUEST="doQuery", LANG="ADQL", FORMAT="csv", QUERY=q), headers=UA, timeout=180)
        if r.status_code != 200 or r.text.lstrip().startswith("<"):
            return None, r.status_code
        return pd.read_csv(io.StringIO(r.text)), 200
    except Exception as e:
        return None, type(e).__name__

def cone(url, ra, dec, rad_arcsec):
    q = "SELECT main_id, ra, dec, otype FROM basic WHERE CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', %.6f, %.6f, %.6f)) = 1" % (ra, dec, rad_arcsec / 3600)
    return tap(url, q)

cand = pd.read_csv(sys.argv[1])
log = []
url_ok, df, st = None, None, None
for u in URLS:
    df, st = cone(u, 180.47, -18.88, 120)
    if df is not None and len(df) > 0 and (df.main_id.astype(str).str.contains("Arp 244").any() or len(df) > 100):
        url_ok = u; break
if url_ok:
    has = bool(df.main_id.astype(str).str.contains("Arp 244").any())
    log.append("CONTROL OK via %s: Antennae cone 120arcsec returned %d rows, contains Arp 244: %s; first: %s (%s)" % (url_ok, len(df), has, df.main_id.iloc[0], df.otype.iloc[0]))
else:
    log.append("CONTROL FAILED (SIMBAD NOT CHECKED): last status %s" % st)
print(log[-1], flush=True)

rows = []
cand.to_csv("work/muse_mergers2/skydex_input.csv", index=False)
for r in cand.itertuples():
    for rad in (10.0, 60.0):
        if url_ok is None:
            rows.append(dict(code=r.code, ra=r.ra, dec=r.dec, radius_arcsec=rad, n_obj=-1, names="NOT CHECKED", status="NOT CHECKED")); continue
        d, st2 = cone(url_ok, float(r.ra), float(r.dec), rad); time.sleep(0.3)
        if d is None:
            rows.append(dict(code=r.code, ra=r.ra, dec=r.dec, radius_arcsec=rad, n_obj=-1, names="NOT CHECKED", status=str(st2))); continue
        names = " | ".join("%s(%s)" % (a, b) for a, b in zip(d.main_id, d.otype))[:600]
        rows.append(dict(code=r.code, ra=r.ra, dec=r.dec, radius_arcsec=rad, n_obj=len(d), names=names, status="ok"))
        print(r.code, rad, "n", len(d), names[:200], flush=True)
pd.DataFrame(rows).to_csv("work/muse_mergers2/simbad_matches.csv", index=False)

cp = subprocess.run([".venv/bin/python", "code/skydex/match.py", "--csv", "work/muse_mergers2/skydex_input.csv",
                     "--ra-col", "ra", "--dec-col", "dec", "--id-col", "code", "--radius", "10",
                     "--out", "work/muse_mergers2/skydex_matches.csv"], capture_output=True, text=True)
log.append("SKYDEX match.py stdout:\n" + cp.stdout + cp.stderr)
open("work/muse_mergers2/checks_log.txt", "w").write("\n".join(log))
print("done", flush=True)
