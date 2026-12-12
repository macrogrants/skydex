"""Figure of the short follow-up on SDSS J134604.41+494957.3: ZTF g, r, i folded on the highest periodogram peak (0.21499 d), binned,
with the 7 faint points marked; phase 0 = maximum light in r (as f25).  -> skydex/wd/roman-wd-j1346-ztf-eclipses/assets/j1346_ztf.webp"""
import os, json, io
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"): os.environ[_v] = "1"
import numpy as np, pandas as pd, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt; from PIL import Image
O = "skydex/wd/roman-wd-j1346-ztf-eclipses/assets"; os.makedirs(O, exist_ok=True)
ph = json.load(open("work/wd/fu/faint_phase_1400.json")); P = ph["period_d"]
z = pd.read_csv("work/wd/fu/raw/1400/ztf_target.csv"); z = z[(z.catflags == 0) & (z.magerr > 0)].copy(); z["y"] = z.mag - z.groupby("oid").mag.transform("median"); z["t"] = z.hjd - 2400000.5
F = pd.read_csv("work/wd/fu/faint_points_1400.csv"); bad = z.hjd.round(6).isin(F.hjd.round(6))
q = z[z.filtercode.isin(["zg", "zr"])]; w = 2 * np.pi * q.t.values / P
cols = [np.ones(len(q)), (q.filtercode == "zr").values * 1.0] + [np.cos(w) * (q.filtercode == b) for b in ("zg", "zr")] + [np.sin(w) * (q.filtercode == b) for b in ("zg", "zr")]
p = np.linalg.lstsq(np.column_stack(cols) / q.magerr.values[:, None], q.y.values / q.magerr.values, rcond=None)[0]; p0 = float((np.arctan2(-p[5], -p[3]) / (2 * np.pi)) % 1)
z["ph"] = (z.t / P - p0) % 1
fig, ax = plt.subplots(1, 1, figsize=(7.5, 6.5), dpi=110); off = {"zg": 0.0, "zr": 2.0, "zi": 4.0}; mk = {"zg": "o", "zr": "s", "zi": "^"}
for b in ("zg", "zr", "zi"):
    d = z[(z.filtercode == b) & ~bad]; e = np.linspace(0, 1, 21); i = np.digitize(d.ph, e) - 1
    m = [np.median(d.y[i == k]) for k in range(20)]; s = [1.2533 * 1.4826 * np.median(np.abs(d.y[i == k] - np.median(d.y[i == k]))) / np.sqrt(max((i == k).sum(), 1)) for k in range(20)]
    c = (e[:-1] + e[1:]) / 2
    for sh in (0, 1): ax.errorbar(c + sh, np.array(m) + off[b], s, fmt=mk[b], color="k", mfc="white" if b != "zr" else "k", ms=5, lw=0.8)
    ax.text(2.03, off[b], "%s  %d pts" % (b[1], len(d)), va="center", fontsize=8)
    f = z[(z.filtercode == b) & bad]
    for sh in (0, 1): ax.plot(f.ph + sh, f.y + off[b], mk[b], color="#d95f02", ms=7, label="points > 5 robust sigma faint (rule T5)" if (b == "zg" and sh == 0) else None)
ax.invert_yaxis(); ax.set_xlim(0, 2.25); ax.set_xlabel("phase of the 0.21499-day periodogram peak (two cycles; 0 = maximum light in r)"); ax.set_ylabel("magnitude minus median (offset by band)")
ax.set_title("SDSS J134604.41+494957.3, ZTF: binned medians (black) and single faint points (orange)", fontsize=9); ax.legend(loc="lower left", fontsize=8); ax.grid(alpha=0.3)
b_ = io.BytesIO(); fig.tight_layout(); fig.savefig(b_, format="png"); b_.seek(0); im = Image.open(b_).convert("RGB"); im.save(O + "/j1346_ztf.webp", quality=85); print("bytes", os.path.getsize(O + "/j1346_ztf.webp"))
