#!/usr/bin/env python
"""Step 5: eclipse-like dips (supplementary sample E), both dates.  Rules: CUTS.md section E.

Per date: threshold S0 from the time-shuffled control evaluated on stars not detected in the real series
(<= 10 over all searched stars); candidates = searched stars with dipS >= S0 that are not periodic survivors.
Per candidate, from the detrended series: all dip events (local maxima of the box filter at the best width,
S >= 5 or >= half the strongest), depth and duration of each, longest run of consecutive points below -2 sigma,
the same window in the 0.2" aperture series, smoothness of the out-of-dip baseline (von Neumann ratio after
masking points below -2.5 sigma and their neighbours), the simultaneous-dip count on the detector (systematics),
and the neighbour (copy) test.  Inverted (brightening) candidates are counted with the same rules as comparison.
Output: work/lmcvar/sel/cand_dips.parquet, dips_cutflow.csv
"""
import os, sys, json
import numpy as np, pandas as pd
from scipy.spatial import cKDTree
sys.path.insert(0, os.path.dirname(__file__))
import vlib as V

S1 = os.path.join(V.W, "s1"); SEL = os.path.join(V.W, "sel")
AP_FRAC, NRUN_MIN = 0.5, 3


def unit(ra, dec):
    ra, dec = np.radians(ra), np.radians(dec)
    return np.c_[np.cos(dec) * np.cos(ra), np.cos(dec) * np.sin(ra), np.sin(dec)]


def box_series(z, w):
    ok = np.isfinite(z); zz = np.clip(np.nan_to_num(z), -8, 8)
    cs = np.r_[0, np.cumsum(zz)]; cn = np.r_[0, np.cumsum(ok)]
    return -(cs[w:] - cs[:-w]) / np.sqrt(np.maximum(cn[w:] - cn[:-w], 1))


def events(z, w, smin):
    """Non-overlapping dip events of width w: list of (start index, S)."""
    s = box_series(z, w).copy(); ev = []
    while True:
        k = int(np.argmax(s))
        if s[k] < smin or len(ev) >= 12: break
        ev.append((k, float(s[k]))); s[max(0, k - w):k + w] = -np.inf
    return sorted(ev)


def longest_run(b):
    best = cur = 0
    for v in b:
        cur = cur + 1 if v else 0; best = max(best, cur)
    return best


def eta_out(z):
    m = np.isfinite(z); low = np.nan_to_num(z, nan=0) < -2.5
    for sh in (-2, -1, 1, 2): low |= np.roll(np.nan_to_num(z, nan=0) < -2.5, sh)
    y = np.where(m & ~low, z, np.nan)
    d = y[1:] - y[:-1]; g = np.isfinite(d)
    if g.sum() < 30: return np.nan
    return float(np.mean(d[g] ** 2) / np.nanvar(y))


if __name__ == "__main__":
    P = pd.read_parquet(os.path.join(SEL, "cand_periodic.parquet"))
    pkey = set(zip(P.det, P.sid))
    allrows = []; cfl = []
    for date in (1, 0):
        st = pd.concat([pd.read_parquet(os.path.join(S1, f"{d}_d{date}_stars.parquet")) for d in V.DETS], ignore_index=True)
        S = st[st.searched].reset_index(drop=True)
        S0 = None
        for s in np.arange(6, 40.01, 0.25):
            if int(((S.sh_dipS >= s) & (S.dipS < s)).sum()) <= 10: S0 = float(s); break
        n_real = int((S.dipS >= S0).sum()); n_inv = int((S.inv_dipS >= S0).sum()); n_sh = int((S.sh_dipS >= S0).sum())
        print(f"date {'AB'[date]}: S0 = {S0}; real dips >= S0: {n_real}; inverted (bumps): {n_inv}; shuffled: {n_sh} (of which real < S0: {int(((S.sh_dipS >= S0) & (S.dipS < S0)).sum())})")
        for sign, lab in ((-1, "dip"), (+1, "bump")):
            col = "dipS" if sign < 0 else "inv_dipS"
            c = S[S[col] >= S0].copy()
            if date == 1: c = c[[(d, s) not in pkey for d, s in zip(c.det, c.sid)]]
            n1 = len(c); rows = []
            for det in V.DETS:
                cd = c[c.det == det]
                if not len(cd): continue
                a = st[st.det == det].reset_index(drop=True); row = {s: i for i, s in enumerate(a.sid.values)}
                mt = np.load(os.path.join(S1, f"{det}_d{date}_meta.npz")); good = mt["good"]; mjd = mt["mjd"][good]
                r = np.load(os.path.join(S1, f"{det}_d{date}_r.npy"), mmap_mode="r")
                zap = np.load(os.path.join(S1, f"{det}_d{date}_rap.npz")); aprow = {s: i for i, s in enumerate(zap["sid"])}
                tree = cKDTree(unit(a.ra.values, a.dec.values))
                for _, e in cd.iterrows():
                    # sign=-1: y = r ; sign=+1: y = -r  (so that events are always dips in y)
                    y = np.array(r[row[e.sid]], "f8")[good] * (1.0 if sign < 0 else -1.0)
                    z = y / e.sig
                    w = int(e.dip_w if sign < 0 else e.inv_dip_w)
                    ev = events(z, w, 5.0)
                    if not ev: continue
                    ev = [v for v in ev if v[1] >= max(5.0, 0.5 * max(x[1] for x in ev))]
                    k0, sbest = max(ev, key=lambda v: v[1])
                    win = slice(k0, k0 + w)
                    depth = -float(np.nanmedian(y[win])); nrun = longest_run(np.nan_to_num(z[max(0, k0 - 2):k0 + w + 2], nan=0) < -2)
                    d = dict(det=det, date=date, sid=int(e.sid), ra=e.ra, dec=e.dec, mag=e.mag, sig=e.sig, kind=lab, S=sbest, w_exp=w, depth=depth, nrun=nrun,
                             n_events=len(ev), ev_mjd=";".join(f"{mjd[min(v[0] + w // 2, len(mjd) - 1)]:.5f}" for v in ev), ev_S=";".join(f"{v[1]:.1f}" for v in ev),
                             ev_depth=";".join(f"{-np.nanmedian(y[v[0]:v[0] + w]):.4f}" for v in ev), t_mid=float(mjd[min(k0 + w // 2, len(mjd) - 1)]),
                             edge=bool(k0 < w or k0 + 2 * w > len(z)), eta_out=eta_out(z), x=e.x, y=e.y)
                    # amendment A5: dip-dominated flux distribution and time-symmetric event
                    p50 = np.nanmedian(y); up = y[y > p50]; s_up = 1.4826 * np.nanmedian(up - p50) * 1.4826 if len(up) > 10 else np.nan
                    d["fraclow"] = float(np.nanmean(y < p50 - 3 * s_up)) if np.isfinite(s_up) else np.nan
                    before = np.nanmedian(y[max(0, k0 - w):k0]) if k0 >= max(3, w // 2) else np.nan
                    after = np.nanmedian(y[k0 + w:k0 + 2 * w]) if k0 + w + max(3, w // 2) <= len(y) else np.nan
                    d["lev_before"] = float(before); d["lev_after"] = float(after)
                    d["asym_t"] = float(abs(before - after) / max(depth, 1e-9)) if np.isfinite(before) and np.isfinite(after) else np.nan
                    d["i_mid"] = int(k0 + w // 2)
                    if e.sid in aprow:
                        ya = np.array(zap["rap"][aprow[e.sid]], "f8")[good] * (1.0 if sign < 0 else -1.0)
                        d["depth_ap"] = -float(np.nanmedian(ya[win])); d["S_ap"] = float(box_series(ya / e.sig_ap, w)[k0]) if np.isfinite(e.sig_ap) and e.sig_ap > 0 else np.nan
                    else:
                        d["depth_ap"] = np.nan; d["S_ap"] = np.nan
                    # neighbours within 2 arcsec: same window, absolute depth
                    nb = [j for j in tree.query_ball_point(unit(np.array([e.ra]), np.array([e.dec]))[0], 2 * np.sin(np.radians(2.0 / 3600) / 2)) if j != row[e.sid] and np.isfinite(a.med.values[j])]
                    d["copy"] = False; d["nb_ratio"] = np.nan; d["nb_sep"] = np.nan
                    if nb:
                        rn = np.array(r[np.sort(nb)], "f8")[:, good] * (1.0 if sign < 0 else -1.0); nb = np.sort(nb)
                        dn = -np.nanmedian(rn[:, win], axis=1); sn = np.array([box_series(rn[q] / max(V.mad(rn[q]), 1e-9), w)[k0] for q in range(len(nb))])
                        ab = np.where(sn >= 5, dn * a.med.values[nb], 0)
                        if (ab > 0).any():
                            q = int(np.argmax(ab)); d["nb_ratio"] = float(ab[q] / max(depth * e.med, 1e-12)); d["copy"] = bool(ab[q] > depth * e.med)
                            d["nb_sep"] = float(np.degrees(np.arccos(np.clip(unit(a.ra.values[[nb[q]]], a.dec.values[[nb[q]]])[0] @ unit(np.array([e.ra]), np.array([e.dec]))[0], -1, 1))) * 3600)
                    rows.append(d)
            R = pd.DataFrame(rows)
            if not len(R): continue
            R["n_simul"] = 0
            R["ok_run"] = R.nrun >= NRUN_MIN
            R["ok_ap"] = (R.S_ap >= 4) & (R.depth_ap >= AP_FRAC * R.depth) & (R.depth_ap <= R.depth / 0.4)
            R["ok_shape"] = (R.fraclow >= 0.03) & (R.asym_t <= 0.5)       # A5 (replaces the flat-baseline rule)
            R["ok_copy"] = ~R["copy"]
            # A5: systematic epochs = 3-exposure time bins holding improbably many of the candidates that pass the other cuts
            pre = (R.ok_run & R.ok_ap & R.ok_shape & R.ok_copy).values
            R["ok_simul"] = True
            from scipy.stats import poisson
            for det, g in R[pre].groupby("det"):
                b = (g.i_mid.values // 3); cnt = np.bincount(b); rate = len(g) / max(len(cnt), 1)
                badb = np.where(poisson.sf(cnt - 1, rate) < 1e-4)[0]
                R.loc[g.index[np.isin(b, badb)], "ok_simul"] = False
                R.loc[g.index, "n_simul"] = cnt[b] - 1
            m = np.ones(len(R), bool); fl = [n1]
            for k in ("ok_run", "ok_ap", "ok_shape", "ok_simul", "ok_copy"):
                m &= R[k].values; fl.append(int(m.sum()))
            R["pass_all"] = m
            cfl.append([("AB"[date]), lab, len(S), int((S[col] >= S0).sum())] + fl)
            allrows.append(R)
    cf = pd.DataFrame(cfl, columns=["date", "kind", "searched", "S>=S0", "not periodic survivor", "run>=3", "aperture", "dip-dominated & symmetric", "not at a systematic epoch", "not copy"])
    cf.to_csv(os.path.join(SEL, "dips_cutflow.csv"), index=False); print(cf.to_string())
    A = pd.concat(allrows, ignore_index=True); A.to_parquet(os.path.join(SEL, "cand_dips.parquet"))
