"""White-dwarf candidates of Gentile Fusillo et al. (2021, VizieR J/MNRAS/508/3877/maincat) around every imaging pointing of the release.
Cones are built from the exact exposure pointings (work/wd/pointings.csv); VizieR is queried through the CfA mirror (the CDS host returned 404 on 2026-12-11).
-> work/wd/gf21_raw.csv (all rows returned, de-duplicated), work/wd/cones.csv ; every query logged in work/wd/queries.log. Resumable (per-cone cache). Optional arguments k n split the cones over n processes; run once without arguments at the end to merge."""
import sys; sys.path.insert(0, "code/wd")
from wdlib import *
from wdq import now, LOG
import pandas as pd, io, time
VIZ = "https://vizier.cfa.harvard.edu/viz-bin/asu-tsv"
p = pd.read_csv(W + "/pointings.csv"); p = p[pd.to_numeric(p.ra_ref, errors="coerce").notna()].copy()
for c in ("ra_ref", "dec_ref", "roll_ref"): p[c] = p[c].astype(float)
geom = geometry(); allc = np.vstack(list(geom.values())); uc, vc = allc[:, 0].mean(), allc[:, 1].mean(); rmax = np.hypot(allc[:, 0] - uc, allc[:, 1] - vc).max()
th = np.radians(p.roll_ref.values); xi = uc * np.cos(th) + vc * np.sin(th); eta = -uc * np.sin(th) + vc * np.cos(th)
rc = np.zeros(len(p)); dc = np.zeros(len(p))
for i, (x, e, a, b) in enumerate(zip(xi, eta, p.ra_ref.values, p.dec_ref.values)): rc[i], dc[i] = tan_deproject(x, e, a, b)
p["ra_cen"] = rc; p["dec_cen"] = dc; p.to_csv(W + "/pointings_cen.csv", index=False)
JOIN = 0.15; RAD = JOIN + rmax / 3600 + 0.01; cones = []
u = p.drop_duplicates(subset=["ra_cen", "dec_cen"])
key = np.round(u.ra_cen.values * np.cos(np.radians(u.dec_cen.values)) / 0.02).astype(int) * 100000 + np.round(u.dec_cen.values / 0.02).astype(int); u = u.iloc[np.unique(key, return_index=True)[1]]
for a, b in u[["ra_cen", "dec_cen"]].values:
    for c in cones:
        if abs(b - c[1]) < JOIN and sep_arcsec(a, b, c[0], c[1]) < (JOIN - 0.03) * 3600: break
    else: cones.append([a, b])
pd.DataFrame([(i, c[0], c[1], RAD) for i, c in enumerate(cones)], columns=["cone", "ra", "dec", "radius_deg"]).to_csv(W + "/cones.csv", index=False)
print("exposures", len(p), "cones", len(cones), "radius %.3f deg" % RAD, flush=True)
os.makedirs(W + "/gf21_cones", exist_ok=True); s = requests.Session(); s.headers["User-Agent"] = "python-requests"; fails = 0
K, N = (int(sys.argv[1]), int(sys.argv[2])) if len(sys.argv) > 2 else (0, 1)      # optional split: process cones with index % N == K
for i, (a, b) in enumerate(cones):
    dest = W + "/gf21_cones/%04d.tsv" % i
    if os.path.exists(dest) or i % N != K: continue
    st = "FAILED"
    for att in range(4):
        try:
            r = s.get(VIZ, params={"-source": "J/MNRAS/508/3877/maincat", "-c": "%.6f %+.6f" % (a, b), "-c.rd": "%.4f" % RAD, "-out.max": "unlimited", "-out": "**"}, timeout=240)
            if r.status_code == 200 and "#INFO\t-c=" in r.text and "Error" not in r.text[:3000]:
                open(dest, "w").write(r.text); st = "OK"; break
            st = "FAILED: HTTP %d %r" % (r.status_code, r.text[:100])
        except Exception as ex: st = "FAILED: %r" % ex
        time.sleep(5 * (att + 1))
    nrow = sum(1 for l in open(dest) if "\tWDJ" in l or l.startswith("WDJ")) if st == "OK" else -1; fails += st != "OK"
    open(LOG, "a").write("%s\tvizier.cfa.harvard.edu\tgf21 cone %d\t%s rows=%d\t%.6f %.6f r=%.4f\n" % (now(), i, st, nrow, a, b, RAD))
    if i % 50 == 0: print(i, st, nrow, flush=True)
    time.sleep(0.3)
if N > 1: sys.exit(0)
missing = [i for i in range(len(cones)) if not os.path.exists(W + "/gf21_cones/%04d.tsv" % i)]; print("cones missing", len(missing), missing[:20])
frames = []
for i in range(len(cones)):
    f = W + "/gf21_cones/%04d.tsv" % i
    if not os.path.exists(f): continue
    L = [l for l in open(f) if not l.startswith("#") and l.strip()]
    if len(L) < 4: continue
    d = pd.read_csv(io.StringIO(L[0] + "".join(L[3:])), sep="\t", dtype=str); d["cone"] = i; frames.append(d)
d = pd.concat(frames, ignore_index=True); d.columns = [c.strip() for c in d.columns]
for c in d.columns: d[c] = d[c].str.strip() if d[c].dtype == object else d[c]
n0 = len(d); d = d.drop_duplicates(subset=["GaiaEDR3"]); d.to_csv(W + "/gf21_raw.csv", index=False)
open(LOG, "a").write("%s\tvizier.cfa.harvard.edu\tgf21 merge\tOK cones=%d missing=%d rows=%d unique=%d\t(row counts logged per cone before this line were computed with a wrong line test and read 0; the per-cone files are complete, this line gives the true totals)\n" % (now(), len(cones), len(missing), n0, len(d)))
print("cones failed", fails, "rows", n0, "unique sources", len(d))
