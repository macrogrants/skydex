import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import sys
sys.path.insert(0, "code/muse_quench")
import numpy as np
import pandas as pd
from quench_lib import FIELDS, PRIMARY, SECONDARY, load_galaxies, colour_key, colour_name


def gmm2(x, seed=20261212):
    """1-D 2-component Gaussian mixture EM. Returns mu, sigma, weight, crossing."""
    mu = np.array([np.quantile(x, 0.25), np.quantile(x, 0.75)], dtype=float)
    if mu[1] - mu[0] < 0.1:
        mu[1] = mu[0] + 0.1
    sig = np.array([np.std(x) * 0.7] * 2)
    sig = np.maximum(sig, 0.1)
    w = np.array([0.5, 0.5])
    for _ in range(200):
        p = np.empty((len(x), 2))
        for k in range(2):
            p[:, k] = w[k] * np.exp(-0.5 * ((x - mu[k]) / sig[k]) ** 2) / (sig[k] * np.sqrt(2 * np.pi))
        tot = p.sum(axis=1, keepdims=True)
        tot[tot == 0] = 1e-300
        r = p / tot
        nk = r.sum(axis=0)
        w = nk / len(x)
        mu_new = (r * x[:, None]).sum(axis=0) / np.maximum(nk, 1e-9)
        var = (r * (x[:, None] - mu_new[None, :]) ** 2).sum(axis=0) / np.maximum(nk, 1e-9)
        sig = np.sqrt(np.maximum(var, 0.05 ** 2))
        if np.max(np.abs(mu_new - mu)) < 1e-6:
            mu = mu_new
            break
        mu = mu_new
    order = np.argsort(mu)
    mu, sig, w = mu[order], sig[order], w[order]
    grid = np.linspace(mu[0], mu[1], 20001)
    d0 = w[0] * np.exp(-0.5 * ((grid - mu[0]) / sig[0]) ** 2) / sig[0]
    d1 = w[1] * np.exp(-0.5 * ((grid - mu[1]) / sig[1]) ** 2) / sig[1]
    cross = float(grid[np.argmin(np.abs(d0 - d1))])
    return mu, sig, w, cross


def stepzero_colour(d, pair):
    key = colour_key(pair)
    m = (
        (d.m158.values >= 20.0) & (d.m158.values <= 24.0)
        & (d[f"snmin{pair[0]}_{pair[1]}"].values >= 10)
        & np.isfinite(d[key].values)
    )
    x = d[key].values[m].astype(float)
    x = x[(x >= -2) & (x <= 5)]
    edges = np.arange(-2.0, 5.05, 0.1)
    counts, _ = np.histogram(x, bins=edges)
    centres = 0.5 * (edges[:-1] + edges[1:])
    sm = counts.astype(float).copy()
    sm[1:-1] = (counts[:-2] + counts[1:-1] + counts[2:]) / 3.0
    sm[0] = (counts[0] + counts[1]) / 2.0
    sm[-1] = (counts[-1] + counts[-2]) / 2.0
    i1 = int(np.argmax(sm))
    # Amendment A0a (see RULES.md): peak2 must be a LOCAL maximum at least
    # 0.8 mag away with density >= 20% of peak1 (v1 took the global max on
    # the shoulder of a unimodal distribution, giving valley_ratio==1.0
    # identically). Valley is searched strictly between the two peaks.
    loc = np.zeros(len(sm), bool)
    loc[1:-1] = (sm[1:-1] >= sm[:-2]) & (sm[1:-1] >= sm[2:])
    far = np.abs(np.arange(len(centres)) - i1) >= 8
    cand = loc & far & (sm >= 0.20 * sm[i1])
    if cand.any():
        i2 = int(np.argmax(np.where(cand, sm, -1)))
        lo, hi = min(i1, i2), max(i1, i2)
        ival = lo + 1 + int(np.argmin(sm[lo + 1:hi])) if hi - lo >= 2 else lo
        valley_ratio = float(sm[ival] / max(min(sm[i1], sm[i2]), 1e-9))
        bimodal = bool(valley_ratio <= 0.70)
    else:
        i2, ival, valley_ratio, bimodal = i1, i1, float("nan"), False
    mu, sig, w, cross = gmm2(x)
    sep = float(centres[ival]) if bimodal else cross
    hist = pd.DataFrame({"centre": centres, "count": counts, "smoothed": sm})
    summ = dict(
        n=int(len(x)), peak1_mag=float(centres[i1]), peak1_dens=float(sm[i1]),
        peak2_mag=float(centres[i2]), peak2_dens=float(sm[i2]),
        valley_mag=float(centres[ival]), valley_dens=float(sm[ival]),
        valley_ratio=valley_ratio, bimodal=bimodal, separator=sep,
        sep_source=("valley" if bimodal else "gmm_crossing"),
        gmm_mu_lo=float(mu[0]), gmm_mu_hi=float(mu[1]),
        gmm_sig_lo=float(sig[0]), gmm_sig_hi=float(sig[1]),
        gmm_w_lo=float(w[0]), gmm_w_hi=float(w[1]), gmm_crossing=cross,
    )
    return summ, hist


rows, hists = [], []
for prog in FIELDS:
    d = load_galaxies(prog)
    pairs = [PRIMARY[prog]] + SECONDARY[prog]
    for j, pair in enumerate(pairs):
        s, h = stepzero_colour(d, pair)
        s.update(prog=prog, colour=colour_name(pair), is_primary=(j == 0))
        rows.append(s)
        h["prog"] = prog
        h["colour"] = colour_name(pair)
        h["is_primary"] = (j == 0)
        hists.append(h)
        print(prog, colour_name(pair), "primary" if j == 0 else "secondary",
              "n=%d bimodal=%s valley_ratio=%.3f sep=%.3f (%s) peaks %.2f/%.2f valley %.2f gmm %.2f/%.2f w=%.2f/%.2f"
              % (s["n"], s["bimodal"], s["valley_ratio"], s["separator"], s["sep_source"],
                 s["peak1_mag"], s["peak2_mag"], s["valley_mag"],
                 s["gmm_mu_lo"], s["gmm_mu_hi"], s["gmm_w_lo"], s["gmm_w_hi"]), flush=True)

os.makedirs("work/muse_quench/results", exist_ok=True)
pd.DataFrame(rows).to_csv("work/muse_quench/results/stepzero_summary.csv", index=False)
pd.concat(hists, ignore_index=True).to_csv("work/muse_quench/results/stepzero_hist.csv", index=False)
print("saved stepzero_summary.csv and stepzero_hist.csv")
