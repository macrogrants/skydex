import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import sys, re, json, warnings, numpy as np, pandas as pd
warnings.simplefilter("ignore")
sys.path.insert(0, "code/muse_prism"); import speclib as SP
from matplotlib.path import Path
# usage: 02_coverage.py <objects.csv> <out.csv>
# Coverage over usable PRISM (program,detector) per hiermodel.json a_off exposures (RULES P1/P5).
FM = json.load(open("work/muse_prism/spec/hiermodel.json"))
usable_exps = set()
for key, m in FM.items():
    if key.startswith("PRISM") and m.get("usable"):
        usable_exps |= set(m.get("a_off", {}).keys())
print("usable prism exposures with offsets:", len(usable_exps))
O = pd.read_csv(sys.argv[1])
I = pd.read_csv("work/transients2/spec/dispersed_index.csv")
I = I[I.exposure.isin(usable_exps) & (I.element == "PRISM")]
print("index rows usable:", len(I))
rows = []
for e in I.itertuples():
    v = np.array(re.findall(r"[-\d.]+", e.s_region_pred.split("ICRS")[1]), float).reshape(-1, 2); c = v.mean(0); cd = np.cos(np.radians(c[1]))
    P = Path(np.c_[(v[:, 0] - c[0]) * cd, v[:, 1] - c[1]] * 1.03)
    ins = P.contains_points(np.c_[(O.ra.values - c[0]) * cd, (O.dec.values - c[1])])
    if not ins.any(): continue
    w = SP.wcs_of(e.exposure)
    x, y = w.invert(O.ra.values[ins], O.dec.values[ins])
    sub = O[ins].reset_index(drop=True)
    for k in range(len(sub)):
        if np.isfinite(x[k]) and -0.5 < float(x[k]) < 4087.5 and -0.5 < float(y[k]) < 4087.5:
            rows.append(dict(cid=sub.cid.values[k], exposure=e.exposure, program=int(e.program), detector=int(e.detector) if str(e.detector).isdigit() else e.detector,
                             element=e.element, start=e.start_utc, exptime=e.exptime_s, x0=round(float(x[k]), 2), y0=round(float(y[k]), 2)))
R = pd.DataFrame(rows); R.to_csv(sys.argv[2], index=False)
print("coverage rows:", len(R))
if len(R):
    g = R.groupby("cid").size()
    print("objects with >=2:", int((g >= 2).sum()), " >=3:", int((g >= 3).sum()), " >=4:", int((g >= 4).sum()), " total objects covered:", int((g >= 1).sum()))
    print(g.describe().to_string())
