"""Dossier for a surviving candidate: figures plus a nested-sampling second method (dynesty).

Figures (~/data/hz-planets/dossier/<tag>.png): RV time series with the full model; RVs folded on the candidate
after removing the other fitted signals, offsets and trend; residual periodograms before/after the candidate;
periodograms of each activity indicator with the candidate period marked.

Second method: dynesty nested sampling of one Keplerian (log P within a factor 2 of the search period, K 0-15 m/s,
sqrt(e)cos w, sqrt(e)sin w, phase), with the other signals fixed at their ML values, offsets and trend profiled by
WLS and jitters fixed at ML. Bayes factor ln B = ln Z(1 planet) - ln L(no planet).
"""
import json
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from .data import ROOT
from .rvmodel import fit_full, freq_grid, keplerian, periodogram, wls
from .search import load_star
from .vet import indicator_data, indicator_periodogram

OUT = ROOT / "dossier"


def pl_vec(p):
    return [p["P"], p["K"], np.sqrt(p["e"]) * np.cos(p["w"]), np.sqrt(p["e"]) * np.sin(p["w"]), p["phi0"]]


def run(sid, idx, tag, nlive=400):
    OUT.mkdir(exist_ok=True)
    d = load_star(sid)
    s = json.load(open(ROOT / "search" / f"{sid}.json"))
    d.jit = np.array([s["jit"][n] for n in d.names])
    fit = fit_full(d, [pl_vec(p) for p in s["planets"]])
    pls = fit["planets"]
    X = d.lin_design(True)
    w = 1 / (d.err ** 2 + fit["jit"][d.inst] ** 2)
    others = sum((keplerian(d.tt, *q) for k, q in enumerate(pls) if k != idx), np.zeros_like(d.rv))
    cand = keplerian(d.tt, *pls[idx])
    y_c = d.rv - others - X @ fit["beta"]  # data minus everything but the candidate
    P0 = pls[idx][0]

    fig, ax = plt.subplots(2, 2, figsize=(13, 8.5))
    cols = plt.cm.tab10(np.arange(d.ni))
    for i, n in enumerate(d.names):
        m = d.inst == i
        ax[0, 0].errorbar(d.t[m] - 2450000, (d.rv - X @ fit["beta"])[m], d.err[m], fmt="o", ms=3, color=cols[i], label=n)
        ph = ((d.tt[m] / P0) % 1)
        ax[0, 1].errorbar(ph, y_c[m], np.sqrt(d.err[m] ** 2 + fit["jit"][i] ** 2), fmt="o", ms=3, color=cols[i], alpha=.5)
    tt = np.linspace(d.tt.min(), d.tt.max(), 4000)
    ax[0, 0].plot(tt + d.t0 - 2450000, sum((keplerian(tt, *q) for q in pls), np.zeros_like(tt)), "k-", lw=.6)
    ax[0, 0].set(xlabel="BJD - 2450000", ylabel="RV - offsets - trend (m/s)", title=f"{tag}: all signals")
    ax[0, 0].legend(fontsize=7)
    tp = np.linspace(0, P0, 400)
    ax[0, 1].plot(tp / P0, keplerian(tp, *pls[idx]), "k-")
    ph = (d.tt / P0) % 1
    bins = np.linspace(0, 1, 11)
    bc, bm, be = [], [], []
    for a, b in zip(bins[:-1], bins[1:]):
        m = (ph >= a) & (ph < b)
        if m.sum() > 2:
            bc.append((a + b) / 2); bm.append(np.sum(w[m] * y_c[m]) / w[m].sum()); be.append(1 / np.sqrt(w[m].sum()))
    ax[0, 1].errorbar(bc, bm, be, fmt="s", color="crimson", ms=7, zorder=5, label="binned")
    lim = 4 * pls[idx][1] + 3 * np.median(be)
    ax[0, 1].set(ylim=(-lim, lim), xlabel=f"phase (P = {P0:.1f} d)", ylabel="RV (m/s)",
                 title=f"folded, K = {abs(pls[idx][1]):.2f} m/s, e = {pls[idx][2]**2 + pls[idx][3]**2:.2f}")
    ax[0, 1].legend(fontsize=7)
    fr = freq_grid(d)
    r_with = d.rv - others - cand
    r_wo = d.rv - others
    for r, lab in [(r_wo, "without candidate"), (r_with, "after candidate")]:
        pw, c0 = periodogram(d, r - X @ wls(X, r, w), fr)
        ax[1, 0].plot(1 / fr, pw / c0, lw=.7, label=lab)
    ax[1, 0].axvline(P0, color="crimson", ls=":")
    ax[1, 0].set(xscale="log", xlabel="period (d)", ylabel="Z", title="residual periodogram")
    ax[1, 0].legend(fontsize=7)
    for key in d.ind:
        di = indicator_data(d, key)
        if di is None:
            continue
        f2, Z = indicator_periodogram(di)
        ax[1, 1].plot(1 / f2, Z / Z.max(), lw=.6, label=key)
    ax[1, 1].axvline(P0, color="crimson", ls=":")
    ax[1, 1].set(xscale="log", xlabel="period (d)", ylabel="Z / max", title="activity indicators")
    ax[1, 1].legend(fontsize=7)
    fig.tight_layout()
    fig.savefig(OUT / f"{tag}.png", dpi=110)
    plt.close(fig)

    # --- nested sampling
    import dynesty
    base = d.rv - others

    def lnl_of(resid):
        b = wls(X, resid, w)
        r = resid - X @ b
        return -0.5 * np.sum(w * r ** 2)

    lnL0 = lnl_of(base)
    lo, hi = np.log(P0 / 2), np.log(P0 * 2)

    def ptf(u):
        return np.array([lo + u[0] * (hi - lo), 15 * u[1], 2 * u[2] - 1, 2 * u[3] - 1, 2 * np.pi * u[4]])

    def lnl(x):
        P, K, c, sn, ph = np.exp(x[0]), x[1], x[2], x[3], x[4]
        if c * c + sn * sn > 0.9:
            return -1e300
        return lnl_of(base - keplerian(d.tt, P, K, c, sn, ph))

    smp = dynesty.NestedSampler(lnl, ptf, 5, nlive=nlive, rstate=np.random.default_rng(1), sample="rslice")
    smp.run_nested(dlogz=0.1, print_progress=False)
    res = smp.results
    wts = np.exp(res.logwt - res.logz[-1])
    post = dynesty.utils.resample_equal(res.samples, wts / wts.sum(), rstate=np.random.default_rng(2))
    P, K, e = np.exp(post[:, 0]), post[:, 1], post[:, 2] ** 2 + post[:, 3] ** 2
    q = lambda a: [float(x) for x in np.percentile(a, [16, 50, 84])]
    out = dict(sid=sid, idx=idx, tag=tag, P_ml=P0, K_ml=abs(pls[idx][1]), lnZ1=float(res.logz[-1]),
               lnZ1_err=float(res.logzerr[-1]), lnL0=float(lnL0), lnB=float(res.logz[-1] - lnL0),
               P=q(P), K=q(K), e=q(e), K_gt0_3sigma=float(np.mean(K > 0)),
               prior="logP in [P/2, 2P], K U(0,15), sqrt(e)cos/sin U(-1,1) with e<0.9, phase U(0,2pi)")
    json.dump(out, open(OUT / f"{tag}.json", "w"), indent=1)
    print(json.dumps(out, indent=1))
    return out


if __name__ == "__main__":
    run(int(sys.argv[1]), int(sys.argv[2]), sys.argv[3])
