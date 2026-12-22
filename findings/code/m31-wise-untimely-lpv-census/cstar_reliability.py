"""Per-target reliability of the carbon-star CCF velocities.

cstar_velocities.py degraded references with white noise of an arbitrary level. Here every reference star is given
the *actual* flux level and per-pixel noise (ivar) of each M31 target, placed at a random velocity in [-650, 50],
and measured against the other references. Success = within 30 km/s. Also reports each target's CCF peak against its
highest rival peak (>60 km/s away). Output: results/cstar_reliability.csv
"""
import sys, numpy as np, pandas as pd
from pathlib import Path
src = (Path(__file__).parent / "cstar_velocities.py").read_text(encoding="utf-8")
exec(src[:src.index("# ---------------- references")].replace("Path(__file__)", "Path(sys.argv[0])"))
M = pd.read_csv(C / "desi_cstar_match.csv").drop_duplicates("targetid")
D = pd.read_csv(C / "dsph_cn.csv"); D = D[(D.gal == "Draco") & (D.cn_7877 < .8) & (D.cn_9140 < .8) & (D.snr > 50)]
vel = {int(a): b for a, b in zip(M.targetid, M.rv)} | {int(a): z * CKMS for a, z in zip(D.targetid, D.z)}
spec = fetch(vel)
rest = {t: normalise(w / (1 + vel[t] / CKMS), f, iv) for t, (w, f, iv) in spec.items()}
def combined(obs, skip=None):
    cs = np.array([ccf(*obs, *rest[t]) for t in rest if t != skip])
    return np.nanmean(np.sort(cs, axis=0)[-5:], axis=0)      # mean of the 5 best-matching references at each v
def two_peaks(c):
    v, h = peak(c); far = np.abs(VGRID - v) > 60
    return v, h, np.nanmax(c[far]), VGRID[far][np.nanargmax(c[far])]
V = pd.read_csv(R / "cstar_velocities.csv"); T = fetch(V.targetid); rng = np.random.default_rng(3); out = []
for m in V.itertuples():
    w, f, iv = T[int(m.targetid)]
    v, h, h2, v2 = two_peaks(combined(normalise(w, f, iv)))
    band = (w > 7400) & (w < 8900) & (iv > 0); level = np.nanmedian(f[band]); red_snr = np.nanmedian((f * np.sqrt(iv))[band])
    err, gap = [], []
    for t, (wr, fr, ivr) in spec.items():
        lev = np.nanmedian(fr[(wr > 7400) & (wr < 8900) & (ivr > 0)])
        for _ in range(6):
            vt = rng.uniform(-650, 50)
            fs = np.interp(w, wr / (1 + vel[t] / CKMS) * (1 + vt / CKMS), fr / lev * level)
            fs = fs + rng.normal(size=len(w)) * np.where(iv > 0, 1 / np.sqrt(np.where(iv > 0, iv, 1)), 0)
            a, b, c2, _ = two_peaks(combined(normalise(w, fs, iv), skip=t)); err.append(a - vt); gap.append(b - c2)
    err, gap = np.array(err), np.array(gap); ok = np.abs(err) < 30
    out.append(dict(targetid=m.targetid, final=m.final, red_snr=red_snr, v_first=m.v_ccf, v=v, peak=h, rival=h2, rival_v=v2,
                    gap=h - h2, sim_success=ok.mean(), sim_sigma=1.4826 * np.median(np.abs(err[ok])) if ok.any() else np.nan,
                    sim_gap_median=np.median(gap), sim_success_at_gap=ok[gap >= 0.7 * (h - h2)].mean() if (gap >= 0.7 * (h - h2)).any() else np.nan))
    print(out[-1], flush=True)
O = pd.DataFrame(out); O.to_csv(R / "cstar_reliability.csv", index=False); print(O.round(3).to_string(index=False))
