import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pandas as pd
import gain1026_lib as gl

W = "work/muse_1026gain"
cen = pd.read_csv(f"{W}/census.csv")
meas = cen[cen.measurable].sort_values("det")
target = str(meas.iloc[0]["det"])
nulldet = str(meas.iloc[1]["det"]) if len(meas) > 1 else target

def planted(det, delta):
    f = gl.fgrid(gl.load_det(det, "G"))
    base = gl.single_pipeline(f)
    fp = f + np.asarray(delta)[None, :]
    rec = gl.single_pipeline(fp)
    return base, rec

j = np.arange(32)
rows = []
# Plant A alternating +-4e-3
base, rec = planted(target, 4e-3 * (-1.0) ** j)
expA = 8e-3 * np.array([((-1.0) ** (c + 1) - (-1.0) ** c) / 2 for c in range(31)])
recd = rec["SL"] - base["SL"]
rows.append(dict(plant="A_alternating_4e-3", det=target, corr=gl.pear(recd, expA),
                 rms_ratio=gl.rms(recd) / gl.rms(expA),
                 pass_=bool(gl.pear(recd, expA) >= 0.9 and 0.5 <= gl.rms(recd) / gl.rms(expA) <= 2.0)))
# Plant B pedestal 8e-3 at col 16
dB = np.zeros(32); dB[16] = 8e-3
base, rec = planted(target, dB)
expB = np.zeros(31); expB[15] = 8e-3; expB[16] = -8e-3
recd = rec["SL"] - base["SL"]
rows.append(dict(plant="B_pedestal_8e-3_col16", det=target, corr=gl.pear(recd, expB),
                 rms_ratio=gl.rms(recd) / gl.rms(expB),
                 pass_=bool(gl.pear(recd, expB) >= 0.9 and 0.5 <= gl.rms(recd) / gl.rms(expB) <= 2.0)))
# Null plant
base, rec = planted(nulldet, np.zeros(32))
recd = rec["SL"] - base["SL"]
rows.append(dict(plant="null_0", det=nulldet, corr=np.nan, rms_ratio=np.nan,
                 pass_=bool(gl.rms(recd) == 0.0), null_rms=gl.rms(recd)))
df = pd.DataFrame(rows)
df.to_csv(f"{W}/planted_grid.csv", index=False)
allok = bool(df["pass_"].all())
lines = [f"muse_1026gain planted grid tests (RULES 'Stage A planted tests'; target {target}, null {nulldet})"]
for r in df.itertuples():
    if r.plant.startswith("null"):
        lines.append(f" null: differential RMS {r.null_rms:.3e} -> {'PASS' if r.pass_ else 'FAIL'}")
    else:
        lines.append(f" {r.plant} on {r.det}: corr {r.corr:.3f}, RMS ratio {r.rms_ratio:.3f} -> "
                     f"{'PASS' if r.pass_ else 'FAIL'} (frozen corr>=0.9, ratio [0.5,2])")
lines.append(f"ALL PLANTED GRID {'PASS' if allok else 'FAIL'}")
open(f"{W}/planted_grid_report.txt", "w").write("\n".join(lines) + "\n")
print("\n".join(lines), flush=True)
if not allok:
    sys.exit(1)
