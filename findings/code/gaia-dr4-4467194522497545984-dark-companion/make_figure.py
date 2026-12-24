"""Draw orbit.webp from results.json and gaia_transits.csv (needs matplotlib and Pillow)."""
import json, os, sys
import numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image
H = os.path.dirname(os.path.abspath(__file__)); R = json.load(open(os.path.join(H, "results.json"))); d = np.loadtxt(os.path.join(H, "gaia_transits.csv"), delimiter=",", skiprows=1)
plt.rcParams.update({"font.size": 12, "text.color": "#e8e4d8", "axes.labelcolor": "#e8e4d8", "xtick.color": "#b8b4a8", "ytick.color": "#b8b4a8", "axes.edgecolor": "#5a5a5a", "figure.facecolor": "#0d0f14", "axes.facecolor": "#0d0f14"})


def xy(ph, e, ti):
    M = 2 * np.pi * ph; E = M + e * np.sin(M)
    for _ in range(60): E = E - (E - e * np.sin(E) - M) / (1 - e * np.cos(E))
    X, Y = np.cos(E) - e, np.sqrt(1 - e * e) * np.sin(E); A, B, F, G = ti; return B * X + G * Y, A * X + F * Y


fig, (a, b) = plt.subplots(1, 2, figsize=(12, 5.6)); g = np.linspace(0, 1, 500)
for P, e, tp, *ti in R["sample_orbits"]: a.plot(*xy(g, e, ti), color="#6f8fb8", lw=.6, alpha=.3)
P, e, tp = R["best_orbit"]; ti = R["thiele_innes_plx"][:4]; a.plot(*xy(g, e, ti), color="#f3e3b3", lw=2, label="best orbit")
t, an, w, s, pf = d.T; dt = t - 2017.5; x, y = xy((dt - tp) / P, e, ti); S, C = np.sin(an), np.cos(an); B = np.column_stack([S, C, dt * S, dt * C, pf]); o = x * S + y * C; c = np.linalg.lstsq(B / s[:, None], (w - o) / s, rcond=None)[0]; r = w - o - B @ c
ph = ((dt - tp) / P + .5) % 1 - .5; n = 14; ed = np.linspace(-.5, .5, n + 1); lab = "Gaia, averaged by orbital phase"
for i in range(n):
    k = (ph >= ed[i]) & (ph < ed[i + 1])
    if k.sum() < 3: continue
    X = np.column_stack([S[k], C[k]]) / s[k, None]; N = X.T @ X
    if np.linalg.cond(N) > 60: continue
    q = np.linalg.solve(N, X.T @ (r[k] / s[k])); er = np.sqrt(np.diag(np.linalg.inv(N))); pm = xy(np.array([ph[k].mean()]), e, ti); a.errorbar(pm[0] + q[0], pm[1] + q[1], yerr=er[1], xerr=er[0], fmt="o", color="#e58a5a", ms=5, lw=1, label=lab); lab = None
a.plot(0, 0, "+", color="#e8e4d8", ms=10, label="centre of mass"); lim = 2.8; a.set_xlim(lim, -lim); a.set_ylim(-lim, lim); a.set_aspect("equal"); a.set_xlabel("East offset (mas)"); a.set_ylabel("North offset (mas)"); a.set_title("Path of the star's light, 1.92-year orbit", fontsize=13); a.legend(fontsize=9.5, facecolor="#151821", edgecolor="#444", loc="upper right")
m = np.array([float(k) for k in R["d_cap"]]); v = np.array(list(R["d_cap"].values())); k = m <= 3; b.plot(m[k], v[k], "-o", color="#f3e3b3", ms=5, label="one dark object no heavier than this"); b.axhline(R["d_ordinary"], color="#e58a5a", ls="--", label="ordinary star, or a pair of them"); b.axvspan(.55, 1.4, color="#6f8fb8", alpha=.18, lw=0)
b.text(.98, 50, "white dwarf\nmasses", ha="center", color="#a9c0de", fontsize=11); b.set_xlim(.55, 3); b.set_ylim(-2, 90); b.set_xlabel("Heaviest companion allowed (solar masses)"); b.set_ylabel("Increase in χ² over the best orbit"); b.set_title("How badly each companion fits", fontsize=13); b.legend(fontsize=9.5, facecolor="#151821", edgecolor="#444", loc=(.33, .66))
fig.tight_layout(); f = sys.argv[1]; fig.savefig(f + ".png", dpi=120); Image.open(f + ".png").convert("RGB").save(f, "WEBP", quality=84, method=6); os.remove(f + ".png"); print(os.path.getsize(f))
