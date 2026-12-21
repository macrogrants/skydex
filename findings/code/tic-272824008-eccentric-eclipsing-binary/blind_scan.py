"""Two-family eclipse check for Gaia DR4 2012675452206270848 = TIC 272824008 -- blind period scan and false-alarm trials.

  python3 blind_scan.py <out_dir> [n_fap_trials=400] [workers=4]

Reads the photometry tables next to this file (photometry_tess.csv, photometry_ground.csv, tess_eclipse_windows.csv)
and writes <out_dir>/blind_scan_result.json. Needs numpy, pandas and scipy; the 400 trials take tens of CPU-minutes.

1. Trapezoid fits to the TESS S24 and S78 dips (unbinned): mid-time, total duration, depth (bootstrap errors).
2. Dip nights: every instrument's significantly faint epochs merged per night (TESS = fitted mid-time).
3. Blind two-family scan, P = 50-800 d on a log grid fine enough that no epoch drifts by > 0.05 d per step.
   For each P a family is a phase window [left, left + W] that contains a set of dip nights; W is free per family
   (grid 0.15-0.80 d, and >= the span of the dips it covers). A family is CONTRADICTED by a night with normal-level
   points inside its core (central 70 % of W). Score = dip nights covered by two disjoint, non-overlapping,
   uncontradicted families. Stage A (all P, dips only) -> stage B (contradictions) on the shortlist.
4. Hold-out: same scan on TESS + ZTF only; feasible (P, T0_A, T0_B) set -> predict ASAS-SN / NEOWISE / Gaia epochs.
5. False-alarm: random-time trials (dip nights moved to random observed nights, normal points kept), same scan.
"""
from __future__ import annotations

import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.optimize import curve_fit

HERE = Path(__file__).resolve().parent
SID = 2012675452206270848
WGRID = np.array([0.15, 0.2, 0.25, 0.3, 0.35, 0.4, 0.45, 0.5, 0.6, 0.7, 0.8])
CORE = 0.70
PMIN, PMAX = 50.0, 800.0


# ---------------------------------------------------------------- 1. TESS trapezoids
def trap(t, t0, depth, T14, T12, base):
    T12 = np.clip(T12, 1e-3, T14 / 2)
    x = np.abs(t - t0)
    y = np.where(x <= T14 / 2 - T12, 1.0, np.clip((T14 / 2 - x) / T12, 0, 1))
    return base * (1 - depth * y)


def fit_tess(lc, sector, tguess):
    g = lc[(lc.sector == sector) & (np.abs(lc.btjd - tguess) < 2.0)].dropna(subset=["flux"])
    t, f = g.btjd.to_numpy(float), g.flux.to_numpy(float)
    f = f / np.median(f[np.abs(t - tguess) > 0.8])
    p0 = [tguess, 0.25, 0.35, 0.05, 1.0]
    p, _ = curve_fit(trap, t, f, p0=p0, maxfev=20000)
    res = f - trap(t, *p)
    s = 1.4826 * np.median(np.abs(res - np.median(res)))
    rng = np.random.default_rng(1)
    boots = []
    for _ in range(200):
        fb = trap(t, *p) + rng.choice(res, len(res), replace=True)
        try:
            boots.append(curve_fit(trap, t, fb, p0=p, maxfev=20000)[0])
        except Exception:  # noqa: BLE001
            pass
    b = np.array(boots)
    e = b.std(axis=0)
    return dict(sector=int(sector), t0=p[0], t0_err=e[0], depth=p[1], depth_err=e[1], T14_d=p[2], T14_err=e[2],
                T14_h=p[2] * 24, T14_h_err=e[2] * 24, T12_d=float(np.clip(p[3], 1e-3, p[2] / 2)), rms=s, n=len(t))


# ---------------------------------------------------------------- 2. dip nights / normal nights
def nights(P, tess_fit):
    D = P[P.dip].copy()
    D = D.sort_values("t")
    D["night"] = (D.t.diff() > 1.0).cumsum()
    rows = []
    for _, g in D.groupby("night"):
        tt = g.t.to_numpy()
        tess = g.inst.str.startswith("TESS")
        rep = float(np.mean(tt))
        for fit in tess_fit:
            if np.abs(fit["t0"] - rep) < 1.0:
                rep = fit["t0"]
        rows.append(dict(t=rep, t_first=tt.min(), t_last=tt.max(), insts="+".join(sorted(g.inst.unique())),
                         surveys="+".join(sorted(g.inst.str.split("_").str[0].unique())), n=len(g), dm_max=g.dm.max()))
    return pd.DataFrame(rows)


def normal_nights(P):
    N = P[P.normal].copy().sort_values("t")
    return N.t.to_numpy(float), np.floor(N.t.to_numpy(float) - 0.5).astype(np.int64)   # night label for counting


# ---------------------------------------------------------------- 3. scan
def pgrid():
    # step in ln P such that an epoch 6000 d from the reference drifts <= 0.05 d per step at the shortest P
    dlnp = 0.05 / 6000.0
    return np.exp(np.arange(np.log(PMIN), np.log(PMAX), dlnp))


def stageA(Td, Ps, wmax=0.8, chunk=20000):
    """Upper bound on the two-family dip count per P: windows of radius wmax around each dip (any set of span <= W
    is inside the radius-W ball of each member), best window + best disjoint second window."""
    n = len(Td)
    best = np.zeros(len(Ps), int)
    bits = (1 << np.arange(n)).astype(np.int64)
    for s in range(0, len(Ps), chunk):
        P = Ps[s:s + chunk][:, None, None]
        d = Td[None, None, :] - Td[None, :, None]
        off = np.abs(((d / P) + 0.5) % 1.0 - 0.5) * P
        cov = off <= wmax
        cnt = cov.sum(2)
        mask = (cov * bits[None, None, :]).sum(2)
        ja = cnt.argmax(1)
        ma = mask[np.arange(len(ja)), ja]
        ca = cnt[np.arange(len(ja)), ja]
        cb = np.where((mask & ma[:, None]) == 0, cnt, 0).max(1)
        best[s:s + chunk] = ca + cb
    return best


def _wrapd(x, P):
    return ((x / P) + 0.5) % 1.0 * P - P / 2                           # signed offset in (-P/2, P/2]


def families(Td, Tn, Nn, P):
    """Exact stage B at one P. A family = window centred at c with full width W (WGRID); it covers the dip nights
    with |dt| <= W/2 and is CONTRADICTED if any normal-level point has |dt| <= CORE * W/2. Centres: every dip time
    (a TESS dip is its fitted mid-time) and every midpoint between two dips. Returns (score, famA, famB) with the
    best pair of disjoint, non-overlapping, uncontradicted windows; fam = (n, -W, c_index, W, mask, centre_phase)."""
    n = len(Td)
    ph_d = (Td % P)
    ph_n = np.sort(Tn % P)
    cen = list(ph_d)
    for i in range(n):
        for j in range(i + 1, n):
            cen.append((ph_d[i] + _wrapd(ph_d[j] - ph_d[i], P) / 2) % P)
    cands = []
    for ci, c in enumerate(cen):
        dt = np.abs(_wrapd(ph_d - c, P))
        for W in WGRID:
            cov = dt <= W / 2
            if not cov.any():
                continue
            lo, hi = (c - CORE * W / 2) % P, (c + CORE * W / 2) % P
            k0, k1 = np.searchsorted(ph_n, lo), np.searchsorted(ph_n, hi)
            nbad = (k1 - k0) if lo <= hi else (len(ph_n) - k0 + k1)
            if nbad:
                continue
            m = int(sum(1 << int(i) for i in np.flatnonzero(cov)))
            cands.append((int(cov.sum()), -W, ci, W, m, c))
    if not cands:
        return 0, None, None
    # keep, per covered set, the narrowest window
    by = {}
    for cd in cands:
        if cd[4] not in by or cd[3] < by[cd[4]][3]:
            by[cd[4]] = cd
    cands = sorted(by.values(), key=lambda r: (-r[0], r[3]))
    best = (cands[0][0], cands[0], None)
    for ia, a in enumerate(cands[:80]):
        for b in cands:
            if b is a or (a[4] & b[4]):
                continue
            if abs(_wrapd(b[5] - a[5], P)) < (a[3] + b[3]) / 2:
                continue
            sc = a[0] + b[0]
            if sc > best[0] or (sc == best[0] and best[2] is not None and a[3] + b[3] < best[1][3] + best[2][3]):
                best = (sc, a, b)
            break
    return best


def scan(Td, Tn, Nn, Ps=None, slack=1, topk=4000):
    Ps = pgrid() if Ps is None else Ps
    A = stageA(Td, Ps)
    thr = max(2, A.max() - slack)
    idx = np.flatnonzero(A >= thr)
    if len(idx) > topk:
        idx = idx[np.argsort(-A[idx], kind="stable")[:topk]]
    out = []
    for i in idx:
        sc, a, b = families(Td, Tn, Nn, Ps[i])
        if a is not None:
            out.append((sc, Ps[i], a, b))
    if not out:
        return dict(best=0), []
    out.sort(key=lambda r: (-r[0], r[2][3] + (r[3][3] if r[3] else 9)))
    return dict(best=out[0][0], P=out[0][1]), out


def describe(Td, row, labels):
    sc, P, a, b = row
    res = dict(score=int(sc), P=float(P))
    for name, f in (("A", a), ("B", b)):
        if f is None:
            continue
        cov = [labels[i] for i in range(len(Td)) if (f[4] >> i) & 1]
        ts = Td[[i for i in range(len(Td)) if (f[4] >> i) & 1]]
        res[name] = dict(width_d=float(f[3]), n=int(f[0]), epochs=cov, times=[round(float(x), 4) for x in ts])
    return res


def _trial(args):
    seed, Td_n, night_times, Tn, Nn = args
    rng = np.random.default_rng(seed)
    pick = rng.choice(len(night_times), Td_n, replace=False)
    Tr = np.sort(np.array([rng.choice(night_times[k]) for k in pick]))
    keep = np.ones(len(Tn), bool)
    for t in Tr:
        keep &= np.abs(Tn - t) > 0.3
    s, _ = scan(Tr, Tn[keep], Nn[keep], slack=1, topk=1500)
    return s["best"]


def main(d, n_fap=400, workers=4):
    d = Path(d)
    n_fap, workers = int(n_fap), int(workers)
    d.mkdir(parents=True, exist_ok=True)
    P = pd.concat([pd.read_csv(HERE / "photometry_tess.csv"), pd.read_csv(HERE / "photometry_ground.csv")], ignore_index=True)
    P["dip"], P["normal"] = P["dip"].astype(bool), P["normal"].astype(bool)
    lc = pd.read_csv(HERE / "tess_eclipse_windows.csv")
    fits = [fit_tess(lc, 24, 1971.54), fit_tess(lc, 78, 3443.05)]
    res = {"tess_fits": fits}
    print(json.dumps(fits, indent=1, default=float), flush=True)
    N = nights(P, fits)
    labels = [f"{r.surveys}@{r.t:.2f}" for r in N.itertuples()]
    Td = N.t.to_numpy(float)
    # normal points; TESS ones binned (already 30-min) -- the 2 TESS dips' own wings are normal-level too
    Tn, Nn = normal_nights(P)
    print(N.round(4).to_string(index=False), flush=True)
    Ps = pgrid()
    print(f"P grid: {len(Ps)} periods {PMIN}-{PMAX} d", flush=True)
    s, rows = scan(Td, Tn, Nn, Ps)
    top = [describe(Td, r, labels) for r in rows[:15]]
    res["dip_nights"] = N.to_dict(orient="records")
    res["blind_best"] = top[0] if top else None
    res["blind_top"] = top
    # distinct solutions (P separated by > 0.5 d)
    dist = []
    for r in top:
        if all(abs(r["P"] - q["P"]) > 0.5 for q in dist):
            dist.append(r)
    res["blind_distinct"] = dist[:8]
    print("BLIND top distinct:", json.dumps(dist[:6], indent=1), flush=True)
    # solutions at the claimed period for reference
    near = [describe(Td, r, labels) for r in rows if abs(r[1] - 144.507) < 0.2]
    res["near_144.507"] = near[:3]
    # ---------------- hold-out: TESS + ZTF only
    m_tz = N.surveys.str.contains("TESS|ZTF")
    Ptz = P[P.inst.str.startswith(("TESS", "ZTF"))]
    Ntz = nights(Ptz, fits)
    Td_tz = Ntz.t.to_numpy(float)
    Tn_tz, Nn_tz = normal_nights(Ptz)
    s_tz, rows_tz = scan(Td_tz, Tn_tz, Nn_tz, Ps)
    lab_tz = [f"{r.surveys}@{r.t:.2f}" for r in Ntz.itertuples()]
    top_tz = [describe(Td_tz, r, lab_tz) for r in rows_tz[:40]]
    dist_tz = []
    for r in top_tz:
        if all(abs(r["P"] - q["P"]) > 0.5 for q in dist_tz):
            dist_tz.append(r)
    res["holdout_fit_distinct"] = dist_tz[:8]
    print("HOLD-OUT fit (TESS+ZTF) distinct:", json.dumps(dist_tz[:6], indent=1), flush=True)
    # feasible set around the best TESS+ZTF solution: all P (fine grid) that keep the best score with the same
    # family assignment; T0_A / T0_B from the TESS mid-times (family that contains each TESS dip)
    if rows_tz:
        bestsc = rows_tz[0][0]
        Pb = rows_tz[0][1]
        feas = [r for r in rows_tz if r[0] == bestsc and abs(r[1] - Pb) < 2.0]
        fine = np.arange(Pb - 1.0, Pb + 1.0, 0.0005)
        ok = []
        for p in fine:
            sc, a, b = families(Td_tz, Tn_tz, Nn_tz, p)
            if sc >= bestsc:
                ok.append(p)
        ok = np.array(ok)
        res["holdout_feasible_P"] = [float(ok.min()), float(ok.max())] if len(ok) else None
        Plo, Phi = (ok.min(), ok.max()) if len(ok) else (Pb, Pb)
        Pc, sP = (Plo + Phi) / 2, max((Phi - Plo) / np.sqrt(12), 0.0005)
        sc0, fa, fb = families(Td_tz, Tn_tz, Nn_tz, Pc)
        fams = []
        for name, f in (("A", fa), ("B", fb)):
            if f is None:
                continue
            idx = [i for i in range(len(Td_tz)) if (f[4] >> i) & 1]
            tess = [i for i in idx if "TESS" in lab_tz[i]]
            tref = Td_tz[tess[0]] if tess else float(np.mean(Td_tz[idx]))
            # eclipse centre: the TESS mid-time when the family has one, else the window centre near tref
            tc = tref if tess else tref + _wrapd(f[5] - (tref % Pc), Pc)
            # eclipse window = the TESS-measured total duration T14 of that family's eclipse (scan window otherwise)
            T14 = next((ft["T14_d"] for ft in fits if tess and abs(ft["t0"] - tref) < 0.01), float(f[3]))
            fams.append(dict(name=name, W=float(T14), W_scan=float(f[3]), tref=float(tref), tcen=float(tc),
                             epochs=[lab_tz[i] for i in idx]))
        pred = []
        for r in N[~m_tz].itertuples():
            best = None
            for f in fams:
                k = np.round((r.t - f["tcen"]) / Pc)
                tp = f["tcen"] + k * Pc
                sig = max(abs(k) * sP, 0.002)
                o = dict(epoch=f"{r.surveys}@{r.t:.3f}", insts=r.insts, family=f["name"], k=int(k), t_pred=float(tp),
                         dt=float(r.t - tp), half_width=f["W"] / 2, sig=float(sig),
                         inside=bool(abs(r.t - tp) <= f["W"] / 2 + 3 * sig))
                if best is None or abs(o["dt"]) - o["half_width"] < abs(best["dt"]) - best["half_width"]:
                    best = o
            pred.append(best)
        res["holdout"] = dict(score=int(sc0), P_center=float(Pc), P_sigma=float(sP), families=fams, predictions=pred,
                              n_test=len(pred), n_inside=int(sum(p["inside"] for p in pred)))
        print("HOLD-OUT predictions:", json.dumps(res["holdout"], indent=1, default=float), flush=True)
    json.dump(res, open(d / "blind_scan_result.json", "w"), indent=1, default=float)   # before the trials
    # ---------------- false alarm: random-time trials
    allP = P.copy()
    allP["nightlab"] = np.floor(allP.t - 0.5).astype(int)
    night_times = [g.t.to_numpy() for _, g in allP.groupby("nightlab")]
    Tn_all = np.r_[Tn, P[P.dip].t.to_numpy()]                      # under the null the faint points were normal
    Nn_all = np.r_[Nn, np.floor(P[P.dip].t.to_numpy() - 0.5).astype(np.int64)]
    o = np.argsort(Tn_all)
    Tn_all, Nn_all = Tn_all[o], Nn_all[o]
    obs = res["blind_best"]["score"] if res["blind_best"] else 0
    args = [(1000 + i, len(Td), night_times, Tn_all, Nn_all) for i in range(n_fap)]
    with ProcessPoolExecutor(workers) as ex:
        tr = []
        for i, v in enumerate(ex.map(_trial, args, chunksize=2)):
            tr.append(v)
            if (i + 1) % 50 == 0:
                print(f"  FAP trials {i + 1}/{n_fap}: max so far {max(tr)}, >= obs {sum(x >= obs for x in tr)}", flush=True)
        tr = np.array(tr)
    res["fap"] = dict(n_trials=n_fap, observed_best=obs, trial_best_hist={int(k): int(v) for k, v in zip(*np.unique(tr, return_counts=True))},
                      frac_ge_observed=float((tr >= obs).mean()), frac_ge_10=float((tr >= 10).mean()))
    print("FAP:", json.dumps(res["fap"]), flush=True)
    json.dump(res, open(d / "blind_scan_result.json", "w"), indent=1, default=float)


if __name__ == "__main__":
    main(*sys.argv[1:])
