"""muse_bulgecrosstalk 01_manifest: frozen F146 sample (RULES.md).
F146 OK, dates 2026-09-29/30 only, 3 exposures per date at equally spaced
start-order positions (round(linspace)), all 18 detectors."""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import numpy as np, pandas as pd

os.makedirs("work/muse_bulgecrosstalk", exist_ok=True)
d = pd.read_csv("data/index/exposures_1054.csv", dtype={"exp": str})
d = d[(d.filt == "F146") & (d.quality == "OK")].copy()
d["date"] = d.start.str[:10]
d = d[d.date.isin(["2026-09-29", "2026-09-30"])].sort_values("start")
rows = []
for date, g in d.groupby("date"):
    g = g.reset_index(drop=True)
    idx = sorted(set(int(np.floor(v + 0.5)) for v in np.linspace(0, len(g) - 1, 3)))
    for k in idx:
        r = g.iloc[k]
        rows.append(dict(exp=str(r.exp), filt="F146", date=date, start=str(r.start),
                         mjd_mid=float(r.mjd_mid), exptime=float(r.exptime),
                         pick_index_in_date=int(k), n_exp_in_date=int(len(g))))
man = pd.DataFrame(rows)
man.to_csv("work/muse_bulgecrosstalk/sample_exposures.csv", index=False)
tasks = []
for r in man.itertuples():
    for det in range(1, 19):
        tasks.append(dict(exp=r.exp, det=f"wfi{det:02d}", filt=r.filt, date=r.date))
pd.DataFrame(tasks).to_csv("work/muse_bulgecrosstalk/sample_detexp.csv", index=False)
print(man.to_string(index=False))
print(f"exposures={len(man)} detector-exposures={len(tasks)}")
