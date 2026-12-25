"""Draw orbit.webp from results.json, gaia_transits.csv and ground_yearly.csv (needs matplotlib and Pillow).
Usage: python make_figure.py output.webp"""
import json, os, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image
from reproduce import T0, drifts, ground, line, xy

R = json.load(open(os.path.join(H, "results.json"))); d = np.loadtxt(os.path.join(H, "gaia_transits.csv"), delimiter=",", skiprows=1); G = ground(); dr = drifts(G)
plt.rcParams.update({"font.size": 12, "text.color": "#e8e4d8", "axes.labelcolor": "#e8e4d8", "xtick.color": "#b8b4a8", "ytick.color": "#b8b4a8", "axes.edgecolor": "#5a5a5a", "figure.facecolor": "#0d0f14", "axes.facecolor": "#0d0f14"})
t, an, pf, w, s = d.T; t = t - T0; S, C = np.sin(an), np.cos(an); L = np.column_stack([S, C, t * S, t * C])


def path(P, e, tp, plx, c):
    """straight-line part of the star's motion that goes with this orbit, from the Gaia data"""
    x, y = xy(t, P, e, tp, c); return np.linalg.lstsq(L / s[:, None], (w - plx * pf - x * S - y * C) / s, rcond=None)[0]


fig = plt.figure(figsize=(12, 6)); gs = fig.add_gridspec(2, 2, width_ratios=(1.25, 1), hspace=.08, wspace=.1); ax = [fig.add_subplot(gs[0, 0]), fig.add_subplot(gs[1, 0])]; b = fig.add_subplot(gs[:, 1])
P, e, tp, plx, *c = R["ground"]["main"]["best"]; k0 = path(P, e, tp, plx, c); T = np.linspace(2009.5, 2026.3, 500) - T0
for q in R["sample_orbits"]:
    k = path(q[0], q[1], q[2], q[3], q[4:]); o = xy(T, q[0], q[1], q[2], q[4:])
    for i in (0, 1): ax[i].plot(T + T0, k[i] - k0[i] + (k[i + 2] - k0[i + 2]) * T + o[i], color="#6f8fb8", lw=.6, alpha=.35)
o = xy(T, P, e, tp, c)
for i in (0, 1): ax[i].plot(T + T0, o[i], color="#f3e3b3", lw=1.8, label="best orbit")
# Gaia: 2-D positions in quarter-year groups, after removing parallax and straight-line motion
r = w - plx * pf - L @ k0
for q in np.unique(np.floor(t * 3)):
    m = np.floor(t * 3) == q
    if m.sum() < 3: continue
    X = np.column_stack([S[m], C[m]]) / s[m, None]; N = X.T @ X
    if np.linalg.cond(N) > 60: continue
    z = xy(t[m], P, e, tp, c); res = np.linalg.solve(N, X.T @ ((r[m] - z[0] * S[m] - z[1] * C[m]) / s[m])); tm = np.array([t[m].mean()]); z = xy(tm, P, e, tp, c)
    for i in (0, 1): ax[i].plot(tm + T0, z[i] + res[i], "o", color="#ffffff", ms=4, zorder=5, label="Gaia" if q == np.unique(np.floor(t * 3))[1] else None)
for k, col, nm in (("ptf", "#d08fe0", "PTF"), ("ps1", "#e58a5a", "Pan-STARRS1"), ("ztf", "#7fc48f", "ZTF")):
    g = G[k]["target"]; u = g[:, 0] - T0
    for i in (0, 1):
        v = g[:, 1 + i] - dr[k]["mean"][i] * (g[:, 0] - g[:, 0].mean()) - k0[i] - k0[i + 2] * u; ax[i].errorbar(g[:, 0], v, yerr=g[:, 3], fmt="s", ms=4, lw=1, color=col, label=nm)
for i, n in ((0, "East (mas)"), (1, "North (mas)")): ax[i].set_ylabel(n); ax[i].set_xlim(2009.5, 2026.3); ax[i].set_ylim(-36, 36); ax[i].grid(color="#22252e", lw=.6)
ax[0].tick_params(labelbottom=False); ax[0].set_title("Star's wobble, straight-line motion removed", fontsize=13); ax[1].set_xlabel("Year"); ax[1].legend(fontsize=9, ncol=5, facecolor="#151821", edgecolor="#444", loc="lower center", columnspacing=1, handletextpad=.4)
K = R["ground"]; rows = [("Gaia alone", R["gaia"]["all"]), ("Gaia, first and\nlast months cut", R["gaia"]["both"]), ("Gaia + SDSS", K["sdss"]), ("Gaia + PTF", K["ptf"]), ("Gaia + ZTF", K["ztf"]), ("Gaia + SDSS\n+ PTF + ZTF", K["main"]), ("same, survey\nerrors doubled", K["main+loose"]), ("All surveys, with\nPan-STARRS1", K["all"])]
for i, (n, z) in enumerate(rows):
    y = -i; b.plot(14.25, y, ">", color="#6f8fb8", ms=9, clip_on=False); b.plot([z["m2_16"], 14], [y, y], color="#6f8fb8", lw=9, alpha=.30, solid_capstyle="butt"); b.plot([z["m2_9"], 14], [y, y], color="#6f8fb8", lw=9, alpha=.75, solid_capstyle="butt"); b.text(z["m2_16"] - .15, y, "%.1f" % z["m2_16"], ha="right", va="center", fontsize=11)
b.axvspan(0, 1.4, color="#b8b4a8", alpha=.12, lw=0); b.axvspan(1.4, 2.3, color="#e58a5a", alpha=.14, lw=0); b.text(.7, -7.85, "white\ndwarf", ha="center", va="center", fontsize=8); b.text(1.85, -8.4, "neutron\nstar", ha="center", va="center", fontsize=8); b.text(8, .72, "black hole", ha="center", va="center", fontsize=10)
b.set_yticks([-i for i in range(len(rows))]); b.set_yticklabels([n for n, _ in rows], fontsize=10.5); b.yaxis.tick_right(); b.set_xlim(0, 14.6); b.set_ylim(-8.7, 1.15); b.set_xlabel("Companion mass allowed (Suns)"); b.set_title("Lightest companion that fits", fontsize=13)
fig.subplots_adjust(left=.065, right=.855, top=.93, bottom=.1); f = sys.argv[1]; fig.savefig(f + ".png", dpi=120); Image.open(f + ".png").convert("RGB").save(f, "WEBP", quality=84, method=6); os.remove(f + ".png"); print(os.path.getsize(f), "bytes")
