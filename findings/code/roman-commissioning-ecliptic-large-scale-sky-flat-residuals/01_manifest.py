"""muse_eclipticskyflat 01_manifest: build the frozen RULES.md sample.

Read-only inventory: work/muse_eclipticskyflat/../muse_eclipticpersistence/
exposures_full.csv (metadata only). Implements exactly the frozen
algorithm; prints expected vs actual counts; nothing patched silently.
Outputs work/muse_eclipticskyflat/sample.csv (one row per exposure).
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import datetime
import numpy as np, pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.chdir(ROOT)
OUT = "work/muse_eclipticskyflat"

inv = pd.read_csv("work/muse_eclipticpersistence/exposures_full.csv", dtype={"exp": str, "segment": str, "suffix": str})
inv["filt"] = inv["filt"].str.upper()
inv["date"] = inv["start"].str[:10]
inv["mjd_mid"] = inv["start"].apply(lambda s: datetime.datetime.fromisoformat(s).timestamp() / 86400.0 + 40587.0)
inv = inv.sort_values(["prog", "filt", "start"]).reset_index(drop=True)

def texp_class(prog, exptime):
    if int(prog) == 1020 and abs(exptime - 306.75962) < 0.01:
        return "P1020_T307"
    if int(prog) == 1020 and abs(exptime - 120.17387) < 0.01:
        return "P1020_T120"
    if int(prog) == 1083 and abs(exptime - 294.10974) < 0.01:
        return "P1083_T294"
    return "OTHER"

inv["texp_class"] = [texp_class(p, t) for p, t in zip(inv["prog"], inv["exptime"])]
seg_n = inv.groupby("segment")["exp"].transform("count")
inv["segment_n"] = seg_n

rows = []
def add(r, unit_id, unit_type, epoch_count, segment_pos=""):
    rows.append(dict(prog=int(r["prog"]), filt=str(r["filt"]), texp_class=str(r["texp_class"]),
                     unit_id=unit_id, unit_type=unit_type, epoch_count=int(epoch_count),
                     date=str(r["date"]), exp=str(r["exp"]), start=str(r["start"]),
                     mjd_mid=float(r["mjd_mid"]), exptime=float(r["exptime"]),
                     roll_ref=float(r["roll_ref"]), segment=str(r["segment"]),
                     segment_pos=segment_pos, suffix=str(r["suffix"]),
                     pointing_id=str(r["pointing_id"]), dither=str(r["segment"]),
                     source="new"))

# P1020_T307: second OK exposure per (filt, date); unit = epoch date.
g = inv[inv["texp_class"] == "P1020_T307"]
for (filt, date), gg in g.groupby(["filt", "date"]):
    gg = gg.sort_values("start")
    r = gg.iloc[1] if len(gg) >= 2 else gg.iloc[0]
    add(r, f"epoch_{date}", "epoch", 4)

# P1020_T120: suffix _0001 of segments at sorted positions 1,5,9 (1-indexed) [Amendment T1].
g = inv[inv["texp_class"] == "P1020_T120"]
for filt, gg in g.groupby("filt"):
    segs = []
    for seg, sg in gg.groupby("segment"):
        segs.append((sg["start"].min(), seg, sg))
    segs.sort(key=lambda z: z[0])
    for pos in (1, 5, 9):
        sg = segs[pos - 1][2].sort_values("start")
        r = sg[sg["suffix"] == "0001"]
        r = (r.iloc[0] if len(r) else sg.iloc[0])
        add(r, f"strip_s{pos}", "strip", 1, segment_pos=pos)

# P1083_T294 strip only (segments <=3 exposures; stare excluded): suffix
# _0001 of strip segments at sorted positions 1,4,7 (1-indexed) [Amendment T1].
g = inv[(inv["texp_class"] == "P1083_T294") & (inv["segment_n"] <= 3)]
for filt, gg in g.groupby("filt"):
    segs = []
    for seg, sg in gg.groupby("segment"):
        segs.append((sg["start"].min(), seg, sg))
    segs.sort(key=lambda z: z[0])
    for pos in (1, 4, 7):
        sg = segs[pos - 1][2].sort_values("start")
        r = sg[sg["suffix"] == "0001"]
        r = (r.iloc[0] if len(r) else sg.iloc[0])
        add(r, f"strip_s{pos}", "strip", 1, segment_pos=pos)

man = pd.DataFrame(rows).sort_values(["texp_class", "prog", "filt", "unit_id", "start"]).reset_index(drop=True)
os.makedirs(OUT, exist_ok=True)
man.to_csv(f"{OUT}/sample.csv", index=False)

counts = man.groupby("texp_class").size().to_dict()
expected = {"P1020_T307": 28, "P1020_T120": 21, "P1083_T294": 15}
report = [
    f"manifest built {pd.Timestamp.utcnow().isoformat()}",
    f"exposures total: {len(man)} (expected 64 per Amendment T1)",
    f"per texp_class: {counts} (expected {expected})",
    f"det-exposures to read: {len(man) * 18} (expected 1152)",
    f"OTHER texp_class rows in inventory used: {int((inv['texp_class'] == 'OTHER').sum())}",
    f"1083 stare exposures excluded (segment_n>3): {int(((inv['prog'] == 1083) & (inv['segment_n'] > 3)).sum())}",
    "per (texp_class,filt) exposure counts:",
]
for k, v in man.groupby(["texp_class", "filt"]).size().items():
    report.append(f"  {k}: {v}")
txt = "\n".join(report)
open(f"{OUT}/manifest_report.txt", "w").write(txt + "\n")
print(txt)
