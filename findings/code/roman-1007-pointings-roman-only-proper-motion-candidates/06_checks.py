import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
import re, subprocess, sys, time, requests, numpy as np, pandas as pd
W = "work/muse_1007pmroman"
pas = pd.read_csv(W + "/passers_gaia.csv")
unk = pas[pas.unknown_cand].sort_values("S", ascending=False).head(25)
top = pas.sort_values("S", ascending=False).head(10)
sel = pd.concat([unk, top]).drop_duplicates("cluster").copy()
print("check targets %d (unknown_cand %d + top10 union)" % (len(sel), len(unk)), flush=True)
UA = {"User-Agent": "sky-1007pmroman/1.0"}
Q = chr(39)
def tap_cos(url, ra, dec, rad_as, timeout=120):
    q = ("SELECT TOP 10 main_id, otype, ra, dec FROM basic WHERE "
         f"CONTAINS(POINT({Q}ICRS{Q}, ra, dec), CIRCLE({Q}ICRS{Q}, {ra:.6f}, {dec:.6f}, {rad_as/3600.0:.6f})) = 1")
    r = requests.get(url, params={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": q}, headers=UA, timeout=timeout)
    r.raise_for_status()
    return pd.read_csv(pd.io.common.StringIO(r.text)) if r.text.strip() else pd.DataFrame()
def sep_as(ra1, dec1, ra2, dec2):
    a1, d1, a2, d2 = [np.radians(x) for x in (ra1, dec1, ra2, dec2)]
    c = np.sin(d1) * np.sin(d2) + np.cos(d1) * np.cos(d2) * np.cos(a1 - a2)
    return float(np.degrees(np.arccos(np.clip(c, -1, 1))) * 3600)
sim_url = None; canary_note = ""
for u in ["https://simbad.harvard.edu/simbad/sim-tap/sync", "https://simbad.cfa.harvard.edu/simbad/sim-tap/sync"]:
    try:
        d = tap_cos(u, 187.7749, 2.3052, 30.0)
        if d is not None and len(d) > 0:
            sim_url = u; canary_note = "canary 3C273 cone returned %d rows at %s" % (len(d), u); break
    except Exception as e:
        canary_note = "canary failed %s: %r" % (u, e)
print("SIMBAD", canary_note, flush=True)
rows = []
for _, r in sel.iterrows():
    cl = int(r.cluster); ra, dec = float(r.ra_c), float(r.dec_c)
    # Skydex index
    sky_hit = ""; sky_oc = ""
    try:
        cp = subprocess.run([sys.executable, "code/skydex/match.py", "%.6f" % ra, "%.6f" % dec, "10"],
                            capture_output=True, text=True, timeout=180)
        out = (cp.stdout + cp.stderr).strip()
        m = re.search(r": (\d+) match\(es\)", out)
        n = int(m.group(1)) if m else -1
        sky_oc = out.replace("\n", " | ")[:400]
        sky_hit = "HIT %d" % n if n > 0 else ("none" if n == 0 else "NOT_CHECKED rc=%d" % cp.returncode)
    except Exception as e:
        sky_hit = "NOT_CHECKED %r" % e
    # SIMBAD
    s_main = ""; s_type = ""; s_sep = np.nan; s_note = ""
    if sim_url:
        try:
            d = tap_cos(sim_url, ra, dec, 30.0)
            if d is not None and len(d):
                seps = [sep_as(ra, dec, x, y) for x, y in zip(d.ra.values, d.dec.values)]
                j = int(np.argmin(seps))
                s_main = str(d.main_id.values[j]); s_type = str(d.otype.values[j]); s_sep = float(seps[j])
                s_note = "nearest of %d within 30as" % len(d)
            else:
                s_note = "no SIMBAD object within 30 arcsec"
            time.sleep(1.0)
        except Exception as e:
            s_note = "QUERY FAILED %r" % e
    else:
        s_note = "NOT CHECKED - SIMBAD canary failed"
    rows.append(dict(cluster=cl, ra=ra, dec=dec, skydex=sky_hit, skydex_out=sky_oc,
                     simbad_main=s_main, simbad_type=s_type, simbad_sep=s_sep, simbad_note=s_note))
    print(cl, sky_hit, s_main, s_sep, flush=True)
out = pd.DataFrame(rows); out.to_csv(W + "/checks.csv", index=False)
with open(W + "/06_summary.txt", "w") as f:
    f.write(canary_note + "\n"); f.write(out.to_string(index=False) + "\n")
print("CHECKS DONE", flush=True)
