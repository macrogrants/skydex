"""Extra robustness checks for one candidate (asked for before any Skydex draft; not in PREREG, logged as such).

1. Instrument and epoch splits with free offsets: K and phase of a fixed-period sinusoid in each subset
   (offsets, linear and quadratic trend free in each subset). Subsets: each instrument, leave-one-instrument-out,
   before/after the HARPS fibre upgrade (BJD 2457161.5, May 2015), before/after the HIRES CCD upgrade (2453237, Aug 2004).
2. Spectral window: its power at the candidate frequency, and its top peaks, with the aliases they would create.
3. Activity at long periods: each indicator's periodogram value and global FAP at P, P/2 and 2P, plus its highest
   peak in 200-2000 d.
4. Injection-recovery: the candidate removed from the data, then circular Keplerians injected at P U(500,550) d,
   K U(2,3) m/s, random phase; the full blind search (hzp.search.search_data) run; recovered if within 2 % of P.
   Null: the same data without injection, and Gaussian-noise copies of the base model, searched for any
   FAP<1e-3 signal at 400-700 d.
"""
import copy
import json
import sys

import numpy as np

from .data import ROOT
from .dossier import pl_vec
from .rvmodel import Data, fit_full, keplerian, wls
from .search import load_star, search_data
from .vet import indicator_data, indicator_periodogram, window_fap

HARPS_UPGRADE = 2457161.5
HIRES_UPGRADE = 2453237.0


def subset(d, m):
    keep = np.unique(d.inst[m])
    remap = {i: j for j, i in enumerate(keep)}
    s = Data(d.t[m], d.rv[m], d.err[m], np.array([remap[i] for i in d.inst[m]]), [d.names[i] for i in keep])
    s.jit = np.array([d.jit[i] for i in keep])
    return s


def sin_fit(s, P):
    x = s.tt / 365.25
    X = np.column_stack([s.lin_design(True), x ** 2, np.sin(2 * np.pi * s.tt / P), np.cos(2 * np.pi * s.tt / P)])
    # the subset may span its own t0: put the phase on a common absolute zero point
    X[:, -2:] = np.column_stack([np.sin(2 * np.pi * s.t / P), np.cos(2 * np.pi * s.t / P)])
    w = 1 / s.var()
    b = wls(X, s.rv, w)
    cov = np.linalg.pinv((X * w[:, None]).T @ X)
    a, c = b[-2], b[-1]
    K = np.hypot(a, c)
    J = np.array([a, c]) / K
    sK = float(np.sqrt(J @ cov[-2:, -2:] @ J))
    ph = float(np.degrees(np.arctan2(c, a)) % 360)
    sph = float(np.degrees(sK / K))
    return dict(n=int(len(s.t)), span_d=float(s.T), K=float(K), sK=sK, phase_deg=ph, sphase_deg=sph)


def run(sid, idx, tag, n_inj=150, n_null=50, seed=7):
    d = load_star(sid)
    s = json.load(open(ROOT / "search" / f"{sid}.json"))
    d.jit = np.array([s["jit"][n] for n in d.names])
    fit = fit_full(d, [pl_vec(p) for p in s["planets"]])
    pls = fit["planets"]
    P0 = pls[idx][0]
    d.jit = fit["jit"]
    out = dict(sid=sid, tag=tag, P=P0)

    # 1. splits
    others = sum((keplerian(d.tt, *q) for k, q in enumerate(pls) if k != idx and q[0] < 3 * d.T), np.zeros_like(d.rv))
    dd = copy.deepcopy(d); dd.rv = d.rv - others
    sp = {"all": sin_fit(dd, P0)}
    for i, n in enumerate(d.names):
        m = d.inst == i
        if m.sum() >= 8:
            sp[f"only:{n}"] = sin_fit(subset(dd, m), P0)
        sp[f"without:{n}"] = sin_fit(subset(dd, ~m), P0)
    for lab, cut in [("HARPS-fibre-2015", HARPS_UPGRADE), ("HIRES-CCD-2004", HIRES_UPGRADE)]:
        for side, m in [("before", d.t < cut), ("after", d.t >= cut)]:
            if m.sum() >= 15 and np.ptp(d.t[m]) > P0:
                sp[f"{side}:{lab}"] = sin_fit(subset(dd, m), P0)
    # a common HARPS offset (pre and post forced equal) as the opposite extreme of offset handling
    if "HARPS-pre" in d.names and "HARPS-post" in d.names:
        merged = d.inst.copy(); ipost = d.names.index("HARPS-post"); ipre = d.names.index("HARPS-pre")
        merged[merged == ipost] = ipre
        dm = subset(dd, np.ones(len(d.t), bool)); dm.inst = merged.copy()
        keep = np.unique(merged); remap = {i: j for j, i in enumerate(keep)}
        dm = Data(dd.t, dd.rv, dd.err, np.array([remap[i] for i in merged]), [d.names[i] for i in keep])
        dm.jit = np.array([d.jit[i] for i in keep])
        sp["HARPS pre/post one offset"] = sin_fit(dm, P0)
    out["splits"] = sp

    # 2. window function
    t = d.t
    fr = np.linspace(1 / (3 * d.T), 1 / 1.1, 400000)
    W = np.abs(np.exp(2j * np.pi * np.outer(fr[::20], t - t.mean())).sum(1)) ** 2 / len(t) ** 2  # coarse
    fcoarse = fr[::20]
    order = np.argsort(W)[::-1]
    peaks = []
    for j in order:
        if fcoarse[j] < 1 / (2 * d.T):
            continue
        if all(abs(fcoarse[j] - p) > 3 / d.T for p in peaks):
            peaks.append(fcoarse[j])
        if len(peaks) >= 6:
            break
    f0 = 1 / P0
    Wat = float(np.abs(np.exp(2j * np.pi * f0 * (t - t.mean())).sum()) ** 2 / len(t) ** 2)
    out["window"] = dict(power_at_P=Wat, top_peaks=[dict(P=float(1 / p), W=float(W[np.argmin(abs(fcoarse - p))]),
                                                       alias_plus=float(1 / (f0 + p)),
                                                       alias_minus=float(1 / abs(f0 - p)) if abs(f0 - p) > 0 else None)
                                                  for p in peaks])

    # 3. activity at long periods
    act = {}
    for key in d.ind:
        di = indicator_data(d, key)
        if di is None:
            continue
        f2, Z = indicator_periodogram(di)
        row = dict(n=int(len(di.t)))
        for lab, P in [("P", P0), ("P/2", P0 / 2), ("2P", 2 * P0)]:
            if 1 / P >= f2[0]:
                Pk, fap = window_fap(di, f2, Z, 1 / P, 1 / di.T)
                row[lab] = dict(P_peak=Pk, fap=float(fap))
        m = (1 / f2 >= 200) & (1 / f2 <= 2000)
        if m.any():
            j = np.argmax(np.where(m, Z, -1))
            Pk, fap = window_fap(di, f2, Z, f2[j], 1e-9)
            row["highest_200_2000d"] = dict(P=float(1 / f2[j]), fap=float(fap))
        act[key] = row
    out["activity_long"] = act

    # 4. injection-recovery and nulls
    rng = np.random.default_rng(seed)
    base = d.rv - keplerian(d.tt, *pls[idx])
    rec = []
    for k in range(n_inj):
        P, K, ph = rng.uniform(500, 550), rng.uniform(2, 3), rng.uniform(0, 2 * np.pi)
        di = copy.deepcopy(d); di.rv = base + K * np.sin(2 * np.pi * d.tt / P + ph)
        r = search_data(di)
        found = [p["P"] for p in r["planets"]]
        ok = any(abs(f / P - 1) < 0.02 for f in found)
        rec.append(dict(P=P, K=K, ok=bool(ok), found=found))
    out["injection"] = dict(n=n_inj, recovered=int(sum(r["ok"] for r in rec)),
                            by_K={f"{a}-{b}": [int(sum(r["ok"] for r in rec if a <= r["K"] < b)),
                                               int(sum(1 for r in rec if a <= r["K"] < b))]
                                  for a, b in [(2, 2.5), (2.5, 3.01)]},
                            misses=[r for r in rec if not r["ok"]][:10])
    di = copy.deepcopy(d); di.rv = base
    r0 = search_data(di)
    out["null_residuals"] = [p["P"] for p in r0["planets"]]
    model0 = base - (fit["resid"])  # base model without the candidate, no noise
    hits = 0
    for k in range(n_null):
        dn = copy.deepcopy(d)
        dn.rv = model0 + rng.normal(0, np.sqrt(d.err ** 2 + d.jit[d.inst] ** 2))
        r = search_data(dn)
        hits += any(400 <= p["P"] <= 700 for p in r["planets"])
    out["null_noise"] = dict(n=n_null, signals_400_700d=hits)
    json.dump(out, open(ROOT / "dossier" / f"{tag}_robust.json", "w"), indent=1, default=float)
    return out


if __name__ == "__main__":
    o = run(int(sys.argv[1]), int(sys.argv[2]), sys.argv[3])
    print(json.dumps({k: v for k, v in o.items()}, indent=1, default=float))
