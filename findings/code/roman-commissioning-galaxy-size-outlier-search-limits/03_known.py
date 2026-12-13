import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
# Known-object + overlap checks for ranked pixel-checked passers (RULES §7):
# Skydex match.py, dedupe vs muse_compactgal A3/v2 positions, SIMBAD TAP
# (Harvard, Abell 3128 must-return control), NED TAP (NGC 1316 must-return
# control). Read-only, generic UA, sequential (<=4/host trivially satisfied).
import sys, io, time, subprocess, warnings, glob
warnings.simplefilter("ignore")
import numpy as np, pandas as pd, requests
from scipy.spatial import cKDTree
UA = {"User-Agent": "sky-research-client/1.0 (public-data research; read-only)"}
SIMBAD_URLS = ["https://simbad.harvard.edu/simbad/sim-tap/sync", "https://simbad.cds.unistra.fr/simbad/sim-tap/sync"]
def tap(url, q):
    try:
        r = requests.post(url, data=dict(REQUEST="doQuery", LANG="ADQL", FORMAT="csv", QUERY=q), headers=UA, timeout=180)
        if r.status_code != 200 or r.text.lstrip().startswith("<"): return None
        return pd.read_csv(io.StringIO(r.text)) if r.text.strip() else pd.DataFrame()
    except Exception:
        return None
def simbad_cone(url, ra, dec, rad):
    q = "SELECT main_id, ra, dec, otype FROM basic WHERE CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', %.6f, %.6f, %.3f)) = 1" % (ra, dec, rad / 3600)
    return tap(url, q)
def ned_cone(ra, dec, rad_deg):
    q = "SELECT prefname, ra, dec, prefphytype, z FROM NEDTAP.objdir WHERE CONTAINS(POINT('J2000', ra, dec), CIRCLE('J2000', %.6f, %.6f, %.4f)) = 1" % (ra, dec, rad_deg)
    return tap("https://ned.ipac.caltech.edu/tap/sync", q)
log = []; sim_ok = None; sim_df = None
for u in SIMBAD_URLS:
    sim_df = simbad_cone(u, 52.725, -52.39, 600)
    if sim_df is not None and len(sim_df) > 0: sim_ok = u; break
log.append("SIMBAD control (%s): %s" % (sim_ok or "FAILED", ("Abell3128 600as cone -> %d rows" % len(sim_df)) if sim_ok else "NOT CHECKED"))
ned_df = ned_cone(50.6738, -37.2082, 0.01)
ned_ok = ned_df is not None and len(ned_df) > 0 and ned_df.prefname.astype(str).str.contains("NGC 1316").any()
log.append("NED control: %s" % ("OK (NGC 1316 returned)" if ned_ok else "FAILED -> NED NOT CHECKED"))
frames = []
for f in sorted(glob.glob("work/muse_sizeoutliers/results/pixel_*.csv")):
    d = pd.read_csv(f); d["srcfile"] = f; frames.append(d)
cand = pd.concat(frames, ignore_index=True) if frames else pd.DataFrame()
cand["sid"] = [f"{r.prog}_{r['tail']}_{float(r.ra):.5f}_{float(r.dec):.5f}" for _, r in cand.iterrows()]
cand.to_csv("work/muse_sizeoutliers/results/known_input.csv", index=False)
cp = subprocess.run([".venv/bin/python", "code/skydex/match.py", "--csv", "work/muse_sizeoutliers/results/known_input.csv",
                     "--ra-col", "ra", "--dec-col", "dec", "--id-col", "sid", "--radius", "5",
                     "--out", "work/muse_sizeoutliers/results/skydex_matches.csv"], capture_output=True, text=True)
log.append("SKYDEX match.py rc=%s out(head): %s" % (cp.returncode, " | ".join(cp.stdout.splitlines()[:10])))
log.append("SKYDEX stderr(head): %s" % " | ".join(cp.stderr.splitlines()[:4]))
# compactgal dedupe: A3_pass positions (claiming branch) + v2 field population
def proj(ra, dec, dec0):
    return np.c_[np.asarray(ra, float) * np.cos(np.deg2rad(dec0)) * 3600, np.asarray(dec, float) * 3600]
cg = pd.read_csv("work/muse_compactgal/results/candidates_A3.csv", dtype={"prog": str})
cg3 = cg[cg.A3_pass == True]; cgv2 = pd.read_csv("work/muse_compactgal/results/candidates_v2.csv", dtype={"prog": str})
cand["cg_a3_dist"] = np.nan; cand["cg_v2_dist"] = np.nan
for p in ["1049", "1062", "1084"]:
    sel = cand.prog.astype(str) == p
    if not sel.any(): continue
    dec0 = float(np.nanmedian(cand.loc[sel, "dec"]))
    xy = proj(cand.loc[sel, "ra"], cand.loc[sel, "dec"], dec0)
    for src, col in [(cg3, "cg_a3_dist"), (cgv2, "cg_v2_dist")]:
        s = src[src.prog.astype(str) == p]
        if len(s):
            tr = cKDTree(proj(s.ra, s.dec, dec0)); dd, _ = tr.query(xy)
            cand.loc[sel, col] = dd
rows = []
for _, r in cand.iterrows():
    rec = dict(sid=r.sid, prog=r.prog, tail=r["tail"], ra=float(r.ra), dec=float(r.dec), pixel_class=str(r.pixel_class),
               cg_a3_dist=float(r.cg_a3_dist) if np.isfinite(r.cg_a3_dist) else np.nan,
               cg_v2_dist=float(r.cg_v2_dist) if np.isfinite(r.cg_v2_dist) else np.nan)
    if sim_ok:
        d5 = simbad_cone(sim_ok, rec["ra"], rec["dec"], 5); time.sleep(0.3)
        if d5 is None: rec.update(simbad5="NOT CHECKED", simbad5_names="")
        else: rec.update(simbad5=len(d5), simbad5_names=" | ".join("%s(%s)" % (a, b) for a, b in zip(d5.main_id.astype(str), d5.otype.astype(str)))[:500])
        d30 = simbad_cone(sim_ok, rec["ra"], rec["dec"], 30); time.sleep(0.3)
        if d30 is None: rec.update(simbad30="NOT CHECKED", simbad30_names="")
        else: rec.update(simbad30=len(d30), simbad30_names=" | ".join("%s(%s)" % (a, b) for a, b in zip(d30.main_id.astype(str), d30.otype.astype(str)))[:500])
    else:
        rec.update(simbad5="NOT CHECKED", simbad5_names="", simbad30="NOT CHECKED", simbad30_names="")
    if ned_ok:
        n5 = ned_cone(rec["ra"], rec["dec"], 5 / 3600); time.sleep(0.3)
        if n5 is None: rec.update(ned5="NOT CHECKED", ned5_names="")
        else: rec.update(ned5=len(n5), ned5_names=" | ".join("%s(%s,z=%s)" % (a, b, c) for a, b, c in zip(n5.prefname.astype(str), n5.prefphytype.astype(str), n5.z.astype(str)))[:500])
    else:
        rec.update(ned5="NOT CHECKED", ned5_names="")
    rows.append(rec); print(rec, flush=True)
pd.DataFrame(rows).to_csv("work/muse_sizeoutliers/results/known_matches.csv", index=False)
open("work/muse_sizeoutliers/results/known_log.txt", "w").write("2026-12-12 queries\n" + "\n".join(log) + "\n")
print("\n".join(log)); print("done rows", len(rows))
