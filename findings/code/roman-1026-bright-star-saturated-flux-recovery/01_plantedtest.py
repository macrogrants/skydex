import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import json, sys
import numpy as np
sys.path.insert(0, "code/muse_1026brightflux")
from growthlib import growth_curve

OUT = "work/muse_1026brightflux/results"
os.makedirs(OUT, exist_ok=True)
rng = np.random.default_rng(1026)
N = 181; cx = cy = 90.0
yy, xx = np.mgrid[0:N, 0:N]
TOTAL = 1.0e6  # nJy, planted total flux
BKG = 10.0
sigma = 2.5
core = np.exp(-((xx - cx) ** 2 + (yy - cy) ** 2) / (2 * sigma ** 2))
core = core / core.sum() * TOTAL

# clean planted star
clean = BKG + core + rng.normal(0, 0.5, (N, N))
bkg_c, fl_c, _ = growth_curve(clean, cx, cy, [2, 4, 7.33, 12, 20, 30, 45, 65, 85], 70, 85)
rec_clean = fl_c[30.0] / TOTAL

# saturated planted star: clip the core at 4000 nJy/px, put the clipped excess
# into a one-sided bleed column (x = cx-1..cx+1, extending +y), as a logic test.
CLIP = 4000.0
sat = BKG + np.minimum(core, CLIP)
excess_total = float((core - np.minimum(core, CLIP)).sum())
col = np.zeros((N, N))
length = 80
per_pix = excess_total / (3 * length)
ys = list(range(int(cy) - 1, int(cy) - 1 + length))
for y in ys:
    for x in (int(cx) - 1, int(cx), int(cx) + 1):
        if 0 <= y < N:
            col[y, x] += per_pix
sat = sat + col
bkg_s, fl_s, _ = growth_curve(sat, cx, cy, [2, 4, 7.33, 12, 20, 30, 45, 65, 85], 70, 85)
rec_sat30 = fl_s[30.0] / TOTAL
growth_sat = fl_s[65.0] / fl_s[12.0] if fl_s.get(12.0) else np.nan

ok_clean = abs(rec_clean - 1.0) <= 0.02
ok_sat = (rec_sat30 < 0.80) and (growth_sat > 1.15)
verdict = dict(
    planted_total_nJy=TOTAL, bkg_in=BKG, clip_nJy_per_px=CLIP,
    clean_R30_recovery=float(rec_clean), clean_pass_2pct=bool(ok_clean),
    sat_R30_recovery=float(rec_sat30), sat_F65_over_F12=float(growth_sat),
    sat_gate_fires=bool(ok_sat),
    clean_growth={str(k): float(v) for k, v in sorted(fl_c.items())},
    sat_growth={str(k): float(v) for k, v in sorted(fl_s.items())},
    PASS=bool(ok_clean and ok_sat))
json.dump(verdict, open(os.path.join(OUT, "planted_test.json"), "w"), indent=1)
print(json.dumps(verdict, indent=1)[:2000], flush=True)
print("PLANTED_PASS" if verdict["PASS"] else "PLANTED_FAIL", flush=True)
raise SystemExit(0 if verdict["PASS"] else 2)
