"""muse_m13flatpix 01_manifest: verify the frozen 12-exposure F146 sample.

Read-only over muse_m13skyflat products (RULES Sample): sample.csv F146
rows (12 exposures, 4 per date), all 216 OK frame rows, all grids present.
Epochs frozen from metadata: A = 2026-10-02 (roll ~239.00), B = Nov-04+05
pooled (roll ~206.21). Writes sample12.csv + manifest_report.txt;
fails loudly on any deviation."""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import sys
import numpy as np, pandas as pd

W = "work/muse_m13flatpix"
os.makedirs(W, exist_ok=True)
lines = []
ok = True


def chk(cond, s):
    global ok
    ok = ok and bool(cond)
    lines.append(("PASS " if cond else "FAIL ") + s)


man = pd.read_csv("work/muse_m13skyflat/sample.csv", dtype={"exp": str})
f146 = man[man["filt"] == "F146"].sort_values("start").copy()
chk(len(f146) == 12, f"F146 sample rows == 12 (got {len(f146)})")
per = f146.groupby("date").size().to_dict()
chk(per == {"2026-10-02": 4, "2026-11-04": 4, "2026-11-05": 4}, f"per-date counts {per}")
chk(set(f146["dither"].astype(str)) == {"NONE"}, f"dithers {sorted(set(f146['dither'].astype(str)))}")
rolls = f146.groupby("date")["roll_ref"].agg(["min", "max"])
lines.append("rolls:\n" + rolls.to_string())
chk(abs(float(rolls.loc["2026-10-02", "min"]) - 239.0) < 0.1, "Oct roll ~239 deg")
chk(abs(float(rolls.loc["2026-11-04", "min"]) - 206.2) < 0.1, "Nov-04 roll ~206.2 deg")
chk(abs(float(rolls.loc["2026-11-05", "min"]) - 206.2) < 0.1, "Nov-05 roll ~206.2 deg")

epoch = {"2026-10-02": "A", "2026-11-04": "B", "2026-11-05": "B"}
f146["epoch"] = f146["date"].map(epoch)
f146[["prog", "filt", "date", "epoch", "exp", "start", "mjd_mid", "exptime", "roll_ref", "dither"]].to_csv(
    f"{W}/sample12.csv", index=False)

frames = pd.read_csv("work/muse_m13skyflat/frames.csv", dtype={"exp": str})
ff = frames[frames["exp"].isin(f146["exp"]) & (frames["filt"] == "F146")]
okrows = ff[ff["status"] == "OK"]
chk(len(okrows) == 216, f"F146 OK frame rows == 216 (got {len(okrows)}; total rows {len(ff)})")
bad = okrows[okrows["badq"].fillna("").astype(str).str.len() > 0]
chk(len(bad) == 0, f"OK rows with BADQ mark == 0 (got {len(bad)})")
missing = []
for e in f146["exp"]:
    for d in range(1, 19):
        p = f"work/muse_m13skyflat/grids/{e}_wfi{d:02d}_f146.npz"
        if not os.path.exists(p):
            missing.append(p)
chk(len(missing) == 0, f"missing grid files == 0 (got {len(missing)} {missing[:2]})")
core = okrows.groupby(["date", "det"])["n_core_blocks"].mean()
lines.append("core blocks/frame >0 groups:")
lines.append(str(core[core > 0]))

with open(f"{W}/manifest_report.txt", "w") as fh:
    fh.write("\n".join(lines) + "\n")
print("\n".join(lines))
if not ok:
    sys.exit(1)
print("MANIFEST PASS")
