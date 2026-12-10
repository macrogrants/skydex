#!/usr/bin/env python
"""search.py targets.csv datadir outdir [--inject N]
For each target: (1) re-measure the parent's event in every product covering it,
(2) box matched-filter search of all other data at 0.5x,1x,2x the catalogued duration,
(3) inverted-flux control, (4) window function / period exclusion, (5) optional injection-recovery."""
import sys, csv, os, glob, json
import numpy as np
from stslib import *
SNR_DET = 3.5      # detection threshold used for the exclusion logic
SENS = 7.0         # an epoch counts as 'sensitive' if depth0/sigma_box >= SENS
DFRAC = 0.5        # an event must reach >= DFRAC * depth0
tg = list(csv.DictReader(open(sys.argv[1]))); datadir = sys.argv[2]; outdir = sys.argv[3]
NINJ = int(sys.argv[sys.argv.index("--inject") + 1]) if "--inject" in sys.argv else 0
os.makedirs(outdir, exist_ok=True)
rng = np.random.default_rng(20261209)

def prep(lc, dur_d, inject=None):
    f = lc["flux"].copy()
    if inject is not None:
        tci, dep = inject; f[np.abs(lc["time"] - tci) < dur_d / 2] -= dep
    win = max(1.0, 4 * dur_d)
    return detrend(lc["time"], f, win, lc["cad"])

def scan(lc, y, dur_d):
    b = box_scan(lc["time"], y, dur_d, lc["cad"])
    if b is None: return None
    v = b["valid"]
    if v.sum() < 20: return None
    sig = robust_sigma(b["depth"][v]); med = np.nanmedian(b["depth"][v])
    b["sigma"] = sig; b["snr"] = np.where(v, (b["depth"] - med) / sig, np.nan)
    b["snr_inv"] = np.where(v, -(b["depth"] - med) / sig, np.nan)
    return b

summary = []
for T in tg:
    tic = T["tic"]; t0 = float(T["t0"]); d0c = float(T["depth_ppm"]) * 1e-6; dur0 = float(T["dur_h"]) / 24
    files = sorted(glob.glob(os.path.join(datadir, tic, "**", "*.fits"), recursive=True))
    files = [f for f in files if "fast-lc" not in f and "astrocut" not in f]
    files = [f for f in files if not f.endswith("_tp.fits")]
    lcs = [load_lc(f) for f in files] + [load_lc(f, "DET") for f in files if "hlsp_qlp" in f]
    lcs = [l for l in lcs if l is not None]
    # --- (1) re-measure the parent's event: best duration & depth in each product covering t0
    remeas = []
    for lc in lcs:
        if not (lc["time"][0] < t0 < lc["time"][-1]): continue
        best = None
        for df in (0.5, 0.75, 1.0, 1.5, 2.0, 3.0):
            y = prep(lc, dur0 * df); b = scan(lc, y, dur0 * df)
            if b is None: continue
            m = np.abs(b["tc"] - t0) < max(dur0, 0.15)
            if not m.any() or not np.isfinite(b["snr"][m]).any(): continue
            i = np.where(m)[0][np.nanargmax(b["snr"][m])]
            r = dict(author=lc["author"], sector=lc["sector"], cad_min=round(lc["cad"] * 1440, 1), dur_h=round(dur0 * df * 24, 2),
                     tc=round(float(b["tc"][i]), 4), depth_ppm=round(float(b["depth"][i]) * 1e6, 1), snr=round(float(b["snr"][i]), 1))
            if best is None or r["snr"] > best["snr"]: best = r
        if best: remeas.append(best)
    # reference depth: median of re-measured depths at catalogued-ish duration, else catalogue
    d0 = float(np.median([r["depth_ppm"] for r in remeas])) * 1e-6 if remeas else d0c
    dref = min(d0, d0c) if d0 > 0 else d0c   # conservative: the shallower of parent and re-measured depth
    # --- (2,3) search
    events = []; inv_events = []; cover = []   # cover: (tc array, sensitive bool, hasdet bool) per lc at dur0
    lcstats = []
    for lc in lcs:
        for df in (0.5, 1.0, 2.0):
            dur = dur0 * df
            y = prep(lc, dur); b = scan(lc, y, dur)
            if b is None: continue
            sens = bool(dref / b["sigma"] >= SENS)
            thr_depth = DFRAC * dref
            for sign, store in ((1, events), (-1, inv_events)):
                s = b["snr"] if sign == 1 else b["snr_inv"]
                dd = sign * (b["depth"] - np.nanmedian(b["depth"][b["valid"]]))
                s2 = np.where(dd >= thr_depth, s, np.nan)
                for i in peaks(b["tc"], s2, dd, SNR_DET, 2 * dur):
                    store.append(dict(tic=tic, author=lc["author"], sector=lc["sector"], cad_min=round(lc["cad"] * 1440, 1), dur_h=round(dur * 24, 2),
                                      tc=round(float(b["tc"][i]), 4), depth_ppm=round(float(dd[i]) * 1e6, 1), snr=round(float(s[i]), 2),
                                      dist_edge_d=round(float(b["dist_edge"][i]), 3), is_parent_event=bool(abs(b["tc"][i] - t0) < 2 * max(dur, dur0))))
            if df == 1.0:
                cover.append((b["tc"], b["valid"] & sens, lc["author"], lc["sector"]))
                lcstats.append(dict(author=lc["author"], sector=lc["sector"], cad_min=round(lc["cad"] * 1440, 1), t_start=round(float(lc["time"][0]), 3),
                                    t_end=round(float(lc["time"][-1]), 3), sigma_box_ppm=round(b["sigma"] * 1e6, 1), sensitive=sens,
                                    valid_days=round(float(b["valid"].sum() * dur * 0.125), 2)))
    # --- (5) injection-recovery at catalogued duration and reference depth
    inj = dict(n=0, rec=0, n_sens=0, rec_sens=0)
    if NINJ and lcs:
        for k in range(NINJ):
            lc = lcs[rng.integers(len(lcs))]
            tci = rng.uniform(lc["time"][0], lc["time"][-1])
            if abs(tci - t0) < 1: continue
            y0 = prep(lc, dur0); b0 = scan(lc, y0, dur0)
            if b0 is None: continue
            j = np.argmin(np.abs(b0["tc"] - tci))
            if not b0["valid"][j] or abs(b0["tc"][j]-tci) > dur0: continue      # only score epochs we call covered
            if np.nanmax(np.abs(b0["snr"][max(0,j-16):j+17])) > SNR_DET: continue  # skip epochs with pre-existing events
            y = prep(lc, dur0, inject=(tci, dref)); b = scan(lc, y, dur0)
            m = np.abs(b["tc"] - tci) <= dur0 / 2
            dd = b["depth"] - np.nanmedian(b["depth"][b["valid"]])
            ok = bool(np.any((b["snr"][m] >= SNR_DET) & (dd[m] >= DFRAC * dref)))
            sens = dref / b0["sigma"] >= SENS
            inj["n"] += 1; inj["rec"] += ok
            if sens: inj["n_sens"] += 1; inj["rec_sens"] += ok
    # --- (4) window function: covered epochs on a common grid (step dur0/8) and period exclusion
    res = dict(tic=tic, t0=t0, depth_cat_ppm=d0c * 1e6, depth_ref_ppm=round(dref * 1e6, 1), dur_h=dur0 * 24, n_lc=len(lcs),
               remeasured=remeas, lcstats=lcstats, injection=inj, n_events=len(events), n_inv_events=len(inv_events))
    if cover:
        tmin = min(c[0][0] for c in cover); tmax = max(c[0][-1] for c in cover); step = dur0 / 8
        grid = np.zeros(int((tmax - tmin) / step) + 2, bool)
        for tc, ok, a, s in cover:
            grid[np.round((tc[ok] - tmin) / step).astype(int)] = True
        # epochs blocked by any event (non-parent) at any duration: cannot be used for exclusion
        blocked = np.zeros_like(grid)
        for e in events:
            if e["is_parent_event"]: continue
            w = max(e["dur_h"] / 24, dur0)
            i0 = int((e["tc"] - w - tmin) / step); i1 = int((e["tc"] + w - tmin) / step) + 1
            blocked[max(i0, 0):i1] = True
        usable = grid & ~blocked
        res["covered_days_sensitive"] = round(float(grid.sum() * step), 2)
        res["span"] = [round(tmin, 2), round(tmax, 2)]
        # period grid
        base = max(t0 - tmin, tmax - t0)
        dln = dur0 / (4 * (tmax - tmin)); P = np.exp(np.arange(np.log(1.0), np.log(max(base, 2)), dln))
        excl = np.zeros(len(P), bool)
        nmax = int(base / 1.0) + 1
        for ch in range(0, len(P), 20000):
            p = P[ch:ch + 20000]; e = np.zeros(len(p), bool)
            for n in range(1, nmax + 1):
                act = (~e) & (n * p <= base)
                if not act.any(): 
                    if n * p.min() > base: break
                    continue
                for sgn in (1, -1):
                    te = t0 + sgn * n * p[act]
                    idx = np.round((te - tmin) / step).astype(int)
                    okk = (idx >= 0) & (idx < len(usable))
                    hit = np.zeros(act.sum(), bool); hit[okk] = usable[idx[okk]]
                    ee = e[act]; ee |= hit; e[act] = ee
            excl[ch:ch + 20000] = e
        res["P_grid_n"] = len(P)
        bins = [1, 2, 5, 10, 20, 30, 50, 100, 200, 500, 1000, 5000]
        res["excluded_frac_by_bin"] = {f"{a}-{b}": round(float(excl[(P >= a) & (P < b)].mean()), 4) for a, b in zip(bins[:-1], bins[1:]) if ((P >= a) & (P < b)).any()}
        ne = np.where(~excl)[0]
        res["shortest_allowed_P"] = round(float(P[ne[0]]), 4) if len(ne) else None
        res["excluded_frac_logP_1_to_max"] = round(float(excl.mean()), 4); res["P_max_grid"] = round(float(P[-1]), 1)
        np.savez_compressed(os.path.join(outdir, f"excl_{tic}.npz"), P=P.astype("f4"), excl=excl)
    json.dump(res, open(os.path.join(outdir, f"summary_{tic}.json"), "w"), indent=1)
    for nm, ev in (("events", events), ("inv_events", inv_events)):
        with open(os.path.join(outdir, f"{nm}_{tic}.csv"), "w") as fh:
            w = csv.DictWriter(fh, fieldnames=["tic", "author", "sector", "cad_min", "dur_h", "tc", "depth_ppm", "snr", "dist_edge_d", "is_parent_event"]); w.writeheader(); w.writerows(ev)
    print(tic, "lcs", len(lcs), "remeas", [(r["author"], r["sector"], r["depth_ppm"], r["snr"], r["dur_h"]) for r in remeas], "events", len(events), "inv", len(inv_events),
          "inj", inj, "shortP", res.get("shortest_allowed_P"), "excl", res.get("excluded_frac_by_bin"), flush=True)
