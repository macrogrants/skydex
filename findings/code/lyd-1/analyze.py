#!/usr/bin/env python3
"""LYD 1 (TIC 341593794): is the Gaia DR4 along-scan image one star or two?

Input : gaia_epoch_profiles.csv, one row per Gaia transit (median over CCDs):
        t [days], ang = scan position angle [deg], f1..f3 = moduli of the first
        three Fourier harmonics of the 12-sample window, epoch, fold.
Output: results.json and plot_points.json next to this file.
Needs numpy, pandas, scipy. No network access. Runs in under a minute.
"""
import json
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.optimize import least_squares

HERE = Path(__file__).resolve().parent
PIX = 58.93                                  # along-scan sample size, mas
K = 2 * np.pi * np.arange(1, 4) / 12         # harmonic frequencies, rad per sample
PM = (-30.1, -90.7)                          # Gaia DR4 proper motion (RA*, Dec), mas/yr
rng = np.random.default_rng(341593794)


def shape(v, ang, kind):
    """Harmonic moduli relative to a single star, for scan angles in radians."""
    pa, size, third = v[:3]
    u = K * size * np.cos(ang - pa)[:, None] / PIX
    if kind == "pair":                       # third = flux ratio
        return abs(1 + third * np.exp(1j * u)) / (1 + third)
    return np.exp(-0.5 * (u * third) ** 2)   # one elongated Gaussian source


def fit(ang, y, kind, starts=range(4)):
    best = None
    for p in starts:
        x0 = [p * np.pi / 4, 135, 0.4, 1.1, 1.3, 1.4]
        z = least_squares(lambda v: (shape(v, ang, kind) * v[3:] - y).ravel(), x0,
                          bounds=([-8, 55, 0.02, .3, .3, .3], [8, 250, 1, 5, 5, 5]),
                          loss="soft_l1", f_scale=0.12)
        if best is None or z.cost < best.cost:
            best = z
    return best.x


def held_out(d, ang):
    """Mean absolute error per epoch, each block predicted from the other three."""
    raw = d[["f1", "f2", "f3"]].to_numpy()
    out = np.zeros((len(d), 3))
    for k in range(4):
        te = d.fold.to_numpy() == k
        y = raw / np.median(raw[~te], axis=0)
        out[te, 0] = abs(y[te] - np.median(y[~te], axis=0)).mean(1)
        for j, kind in enumerate(("elongated", "pair"), 1):
            v = fit(ang[~te], y[~te], kind)
            out[te, j] = abs(shape(v, ang[te], kind) * v[3:] - y[te]).mean(1)
    return pd.DataFrame(out, columns=["round", "elongated", "pair"]).groupby(d.epoch.to_numpy()).mean()


d = pd.read_csv(HERE / "gaia_epoch_profiles.csv")
ang = np.radians(d.ang.to_numpy())
raw = d[["f1", "f2", "f3"]].to_numpy()
y = raw / np.median(raw, axis=0)
v = fit(ang, y, "pair")

e = held_out(d, ang)

# Uncertainty: resample whole epochs.
idx = d.groupby("epoch").indices
boot = []
for _ in range(200):
    i = np.concatenate([idx[k] for k in rng.choice(list(idx), len(idx))])
    b = fit(ang[i], y[i], "pair", starts=[round(np.degrees(v[0]) / 45) % 4])
    boot.append([np.degrees(b[0]) % 180, b[1], b[2]])
lo, hi = np.percentile(boot, [16, 84], axis=0)

# Control: same data, scan angles shuffled between epochs. No real pair can survive.
first = d.groupby("epoch").ang.first()
gain0 = (e["round"] - e.pair).mean()
null = []
for _ in range(100):
    s = dict(zip(first.index, rng.permutation(first.to_numpy())))
    a = np.radians(d.epoch.map(s).to_numpy())
    n = held_out(d, a)
    null.append([(n["round"] - n.pair).mean(), int((n.pair < n["round"]).sum())])
null = np.array(null)

res = {
    "transits": len(d), "epochs": int(d.epoch.nunique()),
    "separation_mas": round(v[1], 1), "separation_68pc": [round(lo[1], 1), round(hi[1], 1)],
    "position_angle_deg_mod180": round(np.degrees(v[0]) % 180, 1),
    "position_angle_68pc": [round(lo[0], 1), round(hi[0], 1)],
    "flux_ratio_G": round(v[2], 3), "flux_ratio_68pc": [round(lo[2], 3), round(hi[2], 3)],
    "held_out_error": {k: round(e[k].mean(), 4) for k in e},
    "epochs_pair_beats_elongated": int((e.pair < e.elongated).sum()),
    "epochs_pair_beats_round": int((e.pair < e["round"]).sum()),
    "shuffled_control": {"trials": len(null), "real_gain": round(gain0, 4),
                         "best_shuffled_gain": round(null[:, 0].max(), 4),
                         "most_epochs_won_shuffled": int(null[:, 1].max())},
    "background_star_shift_mas_2017.5_to_2024.8": round(float(np.hypot(*PM) * 7.28)),
}
(HERE / "results.json").write_text(json.dumps(res, indent=1) + "\n")
print(json.dumps(res, indent=1))

# Points for the page: second harmonic per epoch, against the angle to the pair axis.
off = np.degrees(np.arccos(abs(np.cos(ang - v[0]))))
g = pd.DataFrame({"e": d.epoch, "x": off, "y": y[:, 1] / v[4]}).groupby("e").median()
x = np.arange(0, 91, 5)
(HERE / "plot_points.json").write_text(json.dumps({
    "epochs": g.round(3).values.tolist(),
    "two_stars": [[int(a), round(float(b), 3)] for a, b in
                  zip(x, shape(v, v[0] + np.radians(x), "pair")[:, 1])]}) + "\n")
