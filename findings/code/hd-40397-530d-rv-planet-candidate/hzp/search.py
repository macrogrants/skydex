"""Lane A blind search (PREREG.md): iterative likelihood-ratio periodogram + Keplerian fits, per star.

    python -m hzp.search [--null] [--only SID ...] [--workers N]
writes ~/data/hz-planets/search/<sid>.json (or null/<sid>.json for the Gaussian-noise null runs).
"""
import argparse
import json
import os
import sys
import time
import traceback
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

from .data import ROOT, to_data
from .rvmodel import baluev_fap, baluev_fap_std, fit_full, freq_grid, k_uncertainty, periodogram

FAP_THR = 1e-3
MAX_SIG = 6


def refine_peak(d, resid, f0, df):
    fz = np.linspace(f0 - 1.5 * df, f0 + 1.5 * df, 61)
    fz = fz[fz > 0]
    p, _ = periodogram(d, resid, fz)
    return fz[np.argmax(p)], np.max(p)


def sinusoid_init(d, resid, P):
    from .rvmodel import wls
    w = 1.0 / d.var()
    X = np.column_stack([d.lin_design(True), np.cos(2 * np.pi * d.tt / P), np.sin(2 * np.pi * d.tt / P)])
    beta = wls(X, resid, w)
    a, b = beta[-2], beta[-1]
    K = np.hypot(a, b)
    phi = np.arctan2(b, a)
    return [P, K, 0.05, 0.0, -phi]


def search_data(d, fap_thr=FAP_THR, max_sig=MAX_SIG):
    freqs = freq_grid(d)
    df = freqs[1] - freqs[0]
    fit = fit_full(d, [])
    d.jit = fit["jit"]
    signals = []
    planets = []
    for k in range(max_sig):
        kep_free = d.rv - (fit["resid"] + d.lin_design(True) @ fit["beta"])  # = sum of Keplerians
        target = d.rv - kep_free
        p, chi0 = periodogram(d, target, freqs)
        i = int(np.argmax(p))
        f1, pmax = refine_peak(d, target, freqs[i], df)
        # standard normalisation (deviation 2, PREREG): Z = dchi2 / chi2_0, FAP from Baluev 2008 with dH = offsets + trend
        Zs = pmax / chi0
        fap = baluev_fap_std(Zs, freqs[-1], d.tt, 1.0 / d.var(), d.ni + 1)
        # top 5 other peaks (for alias bookkeeping)
        order = np.argsort(p)[::-1]
        others = []
        for j in order:
            if all(abs(freqs[j] - f) > 2 * df for f in [freqs[i]] + [o for o in others]):
                others.append(freqs[j])
            if len(others) >= 5:
                break
        rec = dict(step=k + 1, P_peak=1 / f1, dchi2=float(pmax), Z=float(Zs), fap=float(fap),
                   other_peaks=[float(1 / f) for f in others], jit=[float(x) for x in d.jit])
        if fap >= fap_thr:
            rec["kept"] = False
            signals.append(rec)
            break
        init = sinusoid_init(d, target, 1 / f1)
        new = fit_full(d, planets + [init])
        planets = new["planets"]
        d.jit = new["jit"]
        fit = new
        rec["kept"] = True
        rec["dnll"] = float(-new["nll"])  # filled relative below
        signals.append(rec)
    # final parameters of kept planets
    final = []
    for q in planets:
        P, K, sc, ss, phi0 = q
        e = sc ** 2 + ss ** 2
        others = [o for o in planets if o is not q]
        from .rvmodel import keplerian
        oth = sum((keplerian(d.tt, *o) for o in others), np.zeros_like(d.rv))
        Kc, sK = k_uncertainty(d, P, d.jit, d.rv - oth)
        final.append(dict(P=float(P), K=float(K), e=float(e), w=float(np.arctan2(ss, sc)), phi0=float(phi0),
                          sigK_circ=float(sK), K_circ=float(Kc)))
    return dict(signals=signals, planets=final, jit=dict(zip(d.names, map(float, d.jit))),
                rms_resid=float(np.std(fit["resid"])), n=len(d.t), T=float(d.T), insts=d.names,
                t0=float(d.t0), nll=float(fit["nll"]))


def load_star(sid):
    b = pd.read_csv(ROOT / "stars" / f"{sid}.csv")
    return to_data(b)


def run_one(args):
    sid, null, seed = args
    sub = "null" if null else "search"
    out = ROOT / sub / f"{sid}.json"
    if out.exists():
        return sid, "skip"
    t = time.time()
    try:
        d = load_star(sid)
        if d is None or len(d.t) < 30:
            return sid, "few"
        if null:
            # noise with the star's errors and the jitter of its real-data final model
            real = json.loads((ROOT / "search" / f"{sid}.json").read_text())
            jit = np.array([real["jit"].get(n, 0.0) for n in d.names])
            rng = np.random.default_rng(seed)
            d.rv = rng.normal(0, np.sqrt(d.err ** 2 + jit[d.inst] ** 2))
        res = search_data(d)
        res["sid"] = int(sid)
        res["secs"] = round(time.time() - t, 1)
        out.write_text(json.dumps(res, indent=1))
        return sid, f"{len(res['planets'])} sig in {res['secs']}s"
    except Exception:
        (ROOT / sub / f"{sid}.err").write_text(traceback.format_exc())
        return sid, "error"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--null", action="store_true")
    ap.add_argument("--only", nargs="*", type=int)
    ap.add_argument("--workers", type=int, default=3)
    a = ap.parse_args()
    s = pd.read_csv(ROOT / "sample.csv")
    s = s[s["drop"].fillna("") == ""]
    sids = a.only or list(s.sid.astype(np.int64))
    (ROOT / ("null" if a.null else "search")).mkdir(exist_ok=True)
    # biggest first for load balance
    nmap = dict(zip(s.sid, s.n))
    sids = sorted(sids, key=lambda x: -nmap.get(x, 0))
    jobs = [(sid, a.null, 1000 + i) for i, sid in enumerate(sids)]
    with ProcessPoolExecutor(a.workers) as ex:
        for i, (sid, msg) in enumerate(ex.map(run_one, jobs)):
            print(f"{i+1}/{len(jobs)} {sid} {msg}", flush=True)


if __name__ == "__main__":
    os.environ.setdefault("OMP_NUM_THREADS", "1")
    main()
