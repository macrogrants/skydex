import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
# Skydex index cone (10as) + 2as dedupe vs roman213excess 1061 ranked40/
# verdicts1061 and 1061varnative dispositions (read-only), cap-40 finalists.
import subprocess, numpy as np, pandas as pd
from scipy.spatial import cKDTree
OUT = "work/muse_1061orphan"
F = pd.read_csv(f"{OUT}/finalists_pixel.csv")
F[["rid", "ra", "dec"]].to_csv(f"{OUT}/skydex_in.csv", index=False)
r = subprocess.run([".venv/bin/python", "code/skydex/match.py", "--csv", f"{OUT}/skydex_in.csv",
                    "--id-col", "rid", "--radius", "10", "--out", f"{OUT}/skydex_matches.csv"],
                   capture_output=True, text=True)
open(f"{OUT}/skydex_stdout.txt", "w").write((r.stdout or "") + (r.stderr or ""))
print("rc", r.returncode); print((r.stdout or "")[-1500:])

def unit(ra, dec):
    ra, dec = np.radians(np.asarray(ra, float)), np.radians(np.asarray(dec, float))
    return np.c_[np.cos(dec) * np.cos(ra), np.cos(dec) * np.sin(ra), np.sin(dec)]
def nn2(qra, qdec, cra, cdec):
    t = cKDTree(unit(cra, cdec)); d, i = t.query(unit(qra, qdec), workers=1)
    return 2 * np.arcsin(np.clip(d / 2, 0, 1)) * 206264.80624709636, i

lists = {}
for name, path in [("r213_ranked40", "work/muse_roman213excess/ranked40.csv"),
                   ("r213_verdicts", "work/muse_roman213excess/verdicts1061.csv")]:
    try:
        d = pd.read_csv(path)
        rac = [c for c in d.columns if c.lower().startswith("ra")][0]
        decc = [c for c in d.columns if c.lower().startswith("dec")][0]
        lists[name] = d[[rac, decc]].values; print(name, len(d), rac, decc)
    except Exception as e:
        print(name, "fail", repr(e)[:160])
try:
    d = pd.read_csv("work/muse_1061varnative/results/dispositions.csv")
    rac = [c for c in d.columns if c.lower().startswith("ra")][0]
    decc = [c for c in d.columns if c.lower().startswith("dec")][0]
    lists["varnative_disp"] = d[[rac, decc]].values; print("varnative_disp", len(d), rac, decc)
except Exception as e:
    print("varnative_disp fail", repr(e)[:160])

rows = []
for _, r in F.iterrows():
    row = dict(rid=int(r.rid))
    for name, arr in lists.items():
        if len(arr) == 0: row[name + "_d"] = np.nan; continue
        dd, ii = nn2([r.ra], [r.dec], arr[:, 0], arr[:, 1]); row[name + "_d"] = float(dd[0])
    rows.append(row)
pd.DataFrame(rows).to_csv(f"{OUT}/dedupe.csv", index=False)
print(pd.DataFrame(rows).to_string(index=False))
