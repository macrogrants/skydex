import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
# Known-object checks. SIMBAD/NED cones ONLY for finalists (frozen wave-7 RULES);
# each service first controlled on Abell 3128 600arcsec cone (wave-6 07_checks.py).
# Skydex via match.py on the existing index for extension survivors.
import io, time, subprocess, numpy as np, pandas as pd, requests
UA = {"User-Agent": "sky-research-client/1.0 (public-data research; read-only)"}
SIM = "https://simbad.harvard.edu/simbad/sim-tap/sync"; NED = "https://ned.ipac.caltech.edu/tap/sync"
OUT = "work/muse_smoothpfsc"
log = []
def tap(url, q):
    try:
        r = requests.post(url, data=dict(REQUEST="doQuery", LANG="ADQL", FORMAT="csv", QUERY=q), headers=UA, timeout=180)
        if r.status_code != 200 or r.text.lstrip().startswith("<"):
            return None, f"HTTP {r.status_code}"
        t = r.text.strip(); return (pd.read_csv(io.StringIO(t)) if t else pd.DataFrame()), 200
    except Exception as e:
        return None, type(e).__name__ + ": " + str(e)[:120]
def sep_as(ra, dec, a, b):
    return float(np.hypot((a - ra) * np.cos(np.radians(dec)), b - dec) * 3600)
controls = {}
for name, url, q in [
    ("SIMBAD", SIM, "SELECT main_id, ra, dec, otype FROM basic WHERE CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', 52.7347, -52.4720, 0.1667)) = 1"),
    ("NED", NED, "SELECT prefname, ra, dec, prefphytype FROM NEDTAP.objdir WHERE CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', 52.7347, -52.4720, 0.1667)) = 1")]:
    d, st = tap(url, q); time.sleep(0.5)
    ok = d is not None and len(d) > 0
    controls[name] = ok
    log.append(f"{name} control Abell3128 600as cone 2026-12-13: {'OK ' + str(len(d)) + ' rows' if ok else 'FAILED status ' + str(st) + ' -> NOT CHECKED'}")
    print(log[-1], flush=True)
pix = pd.read_csv(f"{OUT}/results/pixel_classifications.csv", dtype={"prog": str})
cand = pix[(pix.class_op == "D") & (pix.C1_pass == True)].copy()
sf_path = f"{OUT}/results/second_filter.csv"
if os.path.exists(sf_path):
    sf = pd.read_csv(sf_path); cand = cand.merge(sf[["sid", "second_sn_max3as", "C5_pass"]], on="sid", how="left")
    cand["C5_pass"] = cand["C5_pass"].fillna(False)
else:
    cand["second_sn_max3as"] = np.nan; cand["C5_pass"] = False
final = cand[(cand.C5_pass == True) & (cand.is_extension == True)].copy() if len(cand) and "is_extension" in cand.columns else cand[cand.C5_pass == True].copy() if len(cand) else cand
log.append(f"finalists (class D final + C1 + C5 + extension): {len(final)}; provisional D+C1 (all): {len(cand)}")
rows = []
for _, r in final.iterrows():
    rad = max(10.0, float(r.conn_r) if np.isfinite(r.conn_r) else 10.0)
    rec = dict(sid=r.sid, prog="1084", ra=float(r.ra), dec=float(r.dec), cone_arcsec=rad)
    for name, url, qfmt in [("simbad", SIM, "SELECT TOP 20 main_id, ra, dec, otype FROM basic WHERE CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', %.6f, %.6f, %.6f)) = 1"),
                            ("ned", NED, "SELECT TOP 20 prefname, ra, dec, prefphytype FROM NEDTAP.objdir WHERE CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', %.6f, %.6f, %.6f)) = 1")]:
        if not controls.get("SIMBAD" if name == "simbad" else "NED"):
            rec[name] = "NOT CHECKED (control failed 2026-12-13)"; continue
        d, st = tap(url, qfmt % (float(r.ra), float(r.dec), rad / 3600)); time.sleep(0.5)
        if d is None:
            rec[name] = f"NOT CHECKED status {st}"
        elif len(d) == 0:
            rec[name] = f"no rows within {rad:.0f}arcsec"
        else:
            idcol = "main_id" if name == "simbad" else "prefname"; tycol = "otype" if name == "simbad" else "prefphytype"
            ss = [sep_as(float(r.ra), float(r.dec), float(a), float(b)) for a, b in zip(d.ra, d.dec)]; j = int(np.argmin(ss))
            rec[name] = f"nearest {d[idcol].iloc[j]} ({d[tycol].iloc[j]}) at {ss[j]:.1f}arcsec; n={len(d)}"
    rows.append(rec); print(rec, flush=True)
pd.DataFrame(rows).to_csv(f"{OUT}/results/known_checks.csv", index=False)
# Skydex index match on extension survivors (existing index, no rebuild)
ext_csv = f"{OUT}/results/survivors_extension.csv"
if os.path.exists(ext_csv) and os.path.getsize(ext_csv) > 10:
    res = subprocess.run([".venv/bin/python", "code/skydex/match.py", "--csv", ext_csv,
                          "--ra-col", "ra", "--dec-col", "dec", "--radius", "60",
                          "--out", f"{OUT}/results/skydex_matches60_extension.csv"],
                         capture_output=True, text=True)
    open(f"{OUT}/results/skydex_match_log.txt", "w").write(res.stdout + res.stderr)
    log.append("Skydex match.py (existing index, radius 60as) on extension survivors>=6: see skydex_match_log.txt / skydex_matches60_extension.csv")
else:
    log.append("Skydex match.py on extension survivors: no extension survivors file / empty -> NOT CHECKED")
open(f"{OUT}/results/known_log.txt", "w").write("\n".join(log))
print("\n".join(log)); print("final candidates", len(final))
final.to_csv(f"{OUT}/results/final_candidates.csv", index=False)
