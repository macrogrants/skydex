"""muse_m13flatpix 00_pilot: mechanics-only pilot (frozen RULES).

On the first F146 sample exposure, wfi02 (crowded Oct core) and wfi18:
(a) frame_f twice -> identical usable masks and f on usable pixels;
(b) G-refitted plane equals muse_m13skyflat frames.csv plane (1e-9 rel);
(c) difference-array bbox union == naive stamp union exactly (both variants).
Writes work/muse_m13flatpix/pilot_report.txt; exits 1 on any FAIL."""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import sys, time
sys.path.insert(0, "code/muse_m13flatpix")
import numpy as np, pandas as pd
import flatpix_lib as L

W = "work/muse_m13flatpix"
os.makedirs(W, exist_ok=True)
lines = []
ok_all = True


def note(s, ok=True):
    global ok_all
    ok_all = ok_all and ok
    lines.append(("PASS " if ok else "FAIL ") + s)
    print(lines[-1], flush=True)


man = pd.read_csv("work/muse_m13skyflat/sample.csv", dtype={"exp": str})
f146 = man[man["filt"] == "F146"].sort_values("start")
exp0 = str(f146.iloc[0]["exp"])
frames = pd.read_csv("work/muse_m13skyflat/frames.csv", dtype={"exp": str})
lines.append(f"pilot exposure {exp0} ({f146.iloc[0]['date']})")

for det in ("wfi02", "wfi18"):
    t0 = time.time()
    fP1, fB1, uP1, uB1, info1 = L.frame_f(exp0, det)
    fP2, fB2, uP2, uB2, info2 = L.frame_f(exp0, det)
    dt = time.time() - t0
    same_u = bool(np.array_equal(uP1, uP2) and np.array_equal(uB1, uB2))
    maxdf = 0.0
    if uP1.any():
        maxdf = float(np.max(np.abs(fP1[uP1].astype(np.float64) - fP2[uP1].astype(np.float64))))
    note(f"{det} determinism: usableP identical={same_u} usableB identical={np.array_equal(uB1,uB2)} "
         f"max|dfP| on usable={maxdf:.3e} fracP={info1['fracP']:.4f} fracB={info1['fracB']:.4f} "
         f"2-frame time {dt:.1f}s", same_u and maxdf == 0.0)
    row = frames[(frames["exp"] == exp0) & (frames["det"] == det) & (frames["status"] == "OK")]
    if len(row) == 0:
        note(f"{det} plane: no OK skyflat frames.csv row", False)
    else:
        r = row.iloc[0]
        rel = max(abs(info1["plane_a"] - float(r["plane_a_njy_as2"])) / abs(float(r["plane_a_njy_as2"])),
                  abs(info1["plane_bx"] - float(r["bx_njy_as2"])) / max(1e-30, abs(float(r["plane_a_njy_as2"]))),
                  abs(info1["plane_by"] - float(r["by_njy_as2"])) / max(1e-30, abs(float(r["plane_a_njy_as2"]))))
        note(f"{det} plane refit vs skyflat frames.csv: max scaled diff={rel:.3e} "
             f"a={info1['plane_a']:.6e} bx={info1['plane_bx']:.6e} by={info1['plane_by']:.6e} ncat={info1['ncat']}", rel < 1e-9)
    del fP1, fB1, fP2, fB2, uP1, uB1, uP2, uB2

# (c) bbox diff-array == stamp union, both variants, on wfi02 catalogue
cat = L.fetch_cat(f"roman/public/1055/L4/{exp0}_wfi02_f146_cat.parquet")
for bright in (False, True):
    y0, y1, x0, x1 = L.bbox_rects(cat, bright=bright)
    md = L.bbox_union_diff((4088, 4088), y0, y1, x0, x1)
    ms = L.bbox_union_stamp((4088, 4088), y0, y1, x0, x1)
    note(f"bbox union diff==stamp bright={bright}: identical={bool(np.array_equal(md, ms))} "
         f"nrect={len(x0)} masked={int(md.sum())}", bool(np.array_equal(md, ms)))

lines.append("PILOT " + ("PASS" if ok_all else "FAIL"))
with open(f"{W}/pilot_report.txt", "w") as fh:
    fh.write(exp0 + "\n" + "\n".join(lines) + "\n")
if not ok_all:
    sys.exit(1)
print("PILOT PASS")
