"""Offline Gaia BH7 phase test. --live rebuilds the derived table using
albireo a549a772196e6b94a390a1e38336acdc3aa057d0 (Python 3.12+).
BOSZ 2024, Meszaros et al. A&A 688 A197, doi:10.17909/T95G68, CC BY 4.0.
"""
from pathlib import Path
import sys
import tempfile
from urllib.request import urlretrieve

import numpy as np
from scipy.ndimage import gaussian_filter1d
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

here = Path(__file__).resolve().parent
table = here/"transit_ccf.csv"
vel = np.arange(-300, 301)
gamma = np.arange(-200, 201)
host = 1107730481491145216


def rebuild():
    from albireo import gaia_dr4 as ga
    from albireo.grids import air_to_vacuum
    from albireo.library import _bosz_url, _bosz_wave_url, _read_bosz_shard, _BOSZ_FIXED
    raw = ga._datalink_request([host], ga.EPOCH_SPECTRUM, timeout=900)
    z = ga.read_epoch_spectra(raw)[host]
    with tempfile.TemporaryDirectory() as tmp:
        def get(url):
            path = Path(tmp)/url.split("/")[-1]
            urlretrieve(url, path)
            return path

        w = np.loadtxt(get(_bosz_wave_url(20000)))
        keep = (w > 8440) & (w < 8720)
        f, _ = _read_bosz_shard(get(_bosz_url(6750, 4, -.75, **_BOSZ_FIXED)), keep)
        v = np.asarray(air_to_vacuum(w[keep]))
    # Approximate residual instrumental + rotational broadening, km/s.
    c = 299792.458
    g = gaussian_filter1d(f-1, 17/(c*np.diff(np.log(v)).mean()))
    mask = (z.wave > 8470) & (z.wave < 8690)
    wave = z.wave[mask]
    templates = np.array([np.interp(wave/(1+u/c), v, g) for u in vel])
    X = np.vander((wave-8580)/110, 3)
    rows = []
    for y in 1-z.flux[:, mask]:
        ok = np.isfinite(y)
        P = np.linalg.qr(X[ok])[0]
        r = y[ok]-P@(P.T@y[ok])
        T = templates[:, ok]
        rows.append(-(T@r)/np.std(r)/np.linalg.norm(T, axis=1))
    header = "obs_time_rv,deblended_ccds," + ",".join(f"v{i}" for i in vel)
    np.savetxt(table, np.column_stack((z.obs_time_rv, z.deblended_ccds, rows)),
               delimiter=",", fmt=["%.9f", "%d"]+["%.5f"]*len(vel), header=header, comments="")


if "--live" in sys.argv:
    rebuild()
data = np.loadtxt(table, delimiter=",", skiprows=1)
time, clean, C = data[:, 0], data[:, 1] == 0, data[:, 2:]
# BH7 bh_two_body_orbit. TCB days since J2017.5, astrometric node ambiguity.
t = time+2455197.5-(2451545+17.5*365.25)
e, om = .19366203588, np.radians(34.627997)
M = (t+797.18503)*2*np.pi/1821.13196
E = M.copy()
for _ in range(8):
    E -= (E-e*np.sin(E)-M)/(1-e*np.cos(E))
nu = np.arctan2(np.sqrt(1-e**2)*np.sin(E), np.cos(E)-e)
q = np.cos(nu+om)+e*np.cos(om)


def test(ax, use):
    rng = np.random.default_rng(3607)
    # Divide sorted transits at gaps >4 d. Replace q in each group by its mean
    # for observed and shuffled trials so each trial treats close visits identically.
    blocks = np.r_[0, np.flatnonzero(np.diff(t[use]) > 4)+1]
    means = np.array([v.mean() for v in np.split(q[use], blocks[1:])])
    sums = np.add.reduceat(C[use], blocks, axis=0)/np.sqrt(use.sum())
    print("transits, groups", use.sum(), len(blocks))
    grid = np.arange(len(blocks))
    perm = np.array([grid]+[rng.permutation(grid) for _ in range(4999)])
    best = np.full(len(perm), -np.inf)
    for k, color in [(0, "#596575"), (39.25, "#ae4024"), (-39.25, "#155e99")]:
        # Cache the score of every transit group under every phase assignment.
        x = gamma[None, :]+k*means[:, None]+300
        lo = np.floor(x).astype(int)
        r = x-lo
        lookup = sums[:, lo]*(1-r)+sums[:, lo+1]*r
        profile = lookup[grid, grid].sum(0)
        ax.plot(gamma, profile, color=color, label=f"K = {k:+g} km/s", lw=1.6)
        print(k, gamma[profile.argmax()], round(profile.max(), 4))
        if k:
            for i in range(0, len(perm), 100):
                j = slice(i, i+100)
                best[j] = np.maximum(best[j], lookup[grid, perm[j]].sum(1).max(1))
        else:
            stationary = profile.max()
    p = np.mean(best >= best[0]-1e-10)
    print("gain over static, permutation fraction", best[0]-stationary, p)
    ax.set_title(f"{use.sum()} transits   /   phase shuffle p = {p:.3f}", loc="left", fontsize=11)
    ax.set(xlim=(-200, 200), xlabel="Trial systemic velocity (km/s)")
    ax.grid(axis="y", alpha=.22)
    ax.spines[["top", "right"]].set_visible(False)


fig, axs = plt.subplots(1, 2, figsize=(10, 4.4), sharey=True)
test(axs[0], np.ones(len(t), bool))
test(axs[1], clean)
axs[0].set_ylabel("Summed correlation score / √N")
fig.subplots_adjust(left=.08, right=.96, wspace=.11, bottom=.19, top=.73)
fig.text(.08, .91, "Gaia-BH7   /   Can the epoch spectra distinguish orbital motion?", weight="bold", fontsize=14)
fig.legend(*axs[0].get_legend_handles_labels(), loc="upper left", bbox_to_anchor=(.07,.89),
           frameon=False, ncol=3, fontsize=9)
out = here.parents[1]/"assets"/here.name if here.parent.name == "code" else here
out.mkdir(parents=True, exist_ok=True)
fig.savefig(out/"rvs.png", dpi=110)
