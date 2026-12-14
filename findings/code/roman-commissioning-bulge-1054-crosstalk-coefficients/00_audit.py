"""muse_bulgecrosstalk 00_audit: metadata-only inventory (no pixel values).
Regenerates the counts cited in RULES.md from data/index/exposures_1054.csv
and records dedup grep results already checked at freeze time."""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import pandas as pd

os.makedirs("work/muse_bulgecrosstalk", exist_ok=True)
d = pd.read_csv("data/index/exposures_1054.csv", dtype={"exp": str})
lines = []
lines.append(f"exposures_1054 rows={len(d)}")
lines.append("counts by filt/quality:\n" + d.groupby(["filt", "quality"]).size().to_string())
f = d[(d.filt == "F146") & (d.quality == "OK")].assign(date=lambda z: z.start.str[:10])
lines.append("F146 OK by date:\n" + f.groupby("date").size().to_string())
lines.append("roll_ref span (all OK): %.3f deg" % (d.roll_ref.max() - d.roll_ref.min()))
lines.append("dedup: grep -i crosstalk found only code/transients2/d1062_xtalk.py and d1062_shape.py (program 1062 candidate vetting); no muse_bulgecrosstalk folder pre-existed; Skydex listing grep crosstalk: no measurement entry. Checked 2026-12-14.")
open("work/muse_bulgecrosstalk/audit_summary.txt", "w").write("\n".join(lines) + "\n")
print("\n".join(lines))
