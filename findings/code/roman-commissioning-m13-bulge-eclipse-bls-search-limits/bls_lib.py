"""BLS eclipse pipeline for muse_eclipse (RULES.md frozen 2026-12-12T17:27Z).
Box trigger code adapted from code/muse_occulters/dipbox.py (widths extended
for M13); BLS via astropy BoxLeastSquares; folded metrics defined in RULES s4.
Sign convention here: dip pipeline on (z, r); callers pass -z/-r for inverted.
"""
import numpy as np


def _cs0(a):
    return np.concatenate([np.zeros((a.shape[0], 1), a.dtype), np.cumsum(a, axis=1)], axis=1)


def best_box_ext(z, t_h, Ws, clip=30.0):
    """Best dip box (positive S = dip) over widths Ws. z (n,ne) with NaN invalid."""
    n, ne = z.shape
    valid = np.isfinite(z)
    zc = np.clip(-np.nan_to_num(z), -clip, clip)
    zc[~valid] = 0.0
    cs = _cs0(zc); cv = _cs0(valid.astype("f4"))
    med_dt = np.median(np.diff(t_h)) if ne > 1 else 1.0
    Sbest = np.full(n, -np.inf, "f4"); Wbest = np.zeros(n, "i2"); Ibest = np.full(n, -1, "i4")
    for W in Ws:
        if ne < W:
            continue
        ssum = cs[:, W:] - cs[:, :-W]
        nval = cv[:, W:] - cv[:, :-W]
        S = ssum / np.sqrt(float(W))
        S[nval < W] = -np.inf
        if W > 1:
            span = t_h[W - 1:] - t_h[:ne - W + 1]
            bad = span > (W + 1) * 3.0 * med_dt
            if bad.any():
                S[:, bad] = -np.inf
        k = S.argmax(1); v = S[np.arange(n), k]
        upd = v > Sbest
        Sbest[upd] = v[upd]; Wbest[upd] = W; Ibest[upd] = k[upd]
    return Sbest, Wbest, Ibest


def depth_at(rrow, i0, W, win=30):
    ne = len(rrow)
    lo = max(0, i0 - win); hi = min(ne, i0 + W + win)
    inn = rrow[i0:i0 + W]; inn = inn[np.isfinite(inn)]
    out_idx = np.concatenate([np.arange(lo, i0), np.arange(i0 + W, hi)]) if hi > lo else np.array([], int)
    outv = rrow[out_idx]; outv = outv[np.isfinite(outv)]
    if inn.size == 0 or outv.size == 0:
        return np.nan
    return float(-(inn.mean() - np.median(outv)))


def distinct_windows(zrow, t_h, Ws, Smin, maxwin=5):
    """Greedy distinct dip windows on one row. Returns list of (start,W,S)."""
    ne = len(zrow)
    valid0 = np.isfinite(zrow)
    zc0 = np.clip(-np.nan_to_num(zrow), -30, 30)
    zc0[~valid0] = 0.0
    med_dt = np.median(np.diff(t_h)) if ne > 1 else 1.0
    masked = np.zeros(ne, bool)
    wins = []
    for _ in range(maxwin):
        valid = valid0 & ~masked
        zc = np.where(valid, zc0, 0.0)
        cs = np.concatenate([[0.0], np.cumsum(zc)])
        cv = np.concatenate([[0.0], np.cumsum(valid.astype("f8"))])
        best = (-np.inf, -1, 0)
        for W in Ws:
            if ne < W:
                continue
            S = (cs[W:] - cs[:-W]) / np.sqrt(float(W))
            nv = cv[W:] - cv[:-W]
            S[nv < W] = -np.inf
            if W > 1:
                span = t_h[W - 1:] - t_h[:ne - W + 1]
                S[span > (W + 1) * 3.0 * med_dt] = -np.inf
            k = int(np.argmax(S))
            if S[k] > best[0]:
                best = (float(S[k]), k, W)
        if not np.isfinite(best[0]) or best[0] < Smin:
            break
        S, i0, W = best
        wins.append((int(i0), int(W), float(S)))
        lo = max(0, i0 - (W + 2)); hi = min(ne, i0 + W + (W + 2))
        masked[lo:hi] = True
    return wins


def bls_best(t_d, y, dy_const, bands):
    """bands: list of (plo, phi, durations list). Returns list of dicts per band
    with period, duration, transit_time, power (astropy, diagnostic only)."""
    from astropy.timeseries import BoxLeastSquares
    t_d = np.asarray(t_d, "f8"); y = np.asarray(y, "f8")
    good = np.isfinite(y) & np.isfinite(t_d)
    t = t_d[good]; yy = y[good]
    if len(t) < 10:
        return []
    T = float(t.max() - t.min())
    if T <= 0:
        return []
    dy = np.full(len(t), float(dy_const))
    bls = BoxLeastSquares(t, yy, dy=dy)
    out = []
    df = 0.01 / T
    for plo, phi, durs in bands:
        freq = np.arange(1.0 / phi, 1.0 / plo + 0.5 * df, df)
        periods = 1.0 / freq
        try:
            res = bls.power(periods, list(durs))
        except Exception:
            continue
        k = int(np.argmax(res.power))
        out.append(dict(period=float(res.period[k]), duration=float(res.duration[k]),
                        transit_time=float(res.transit_time[k]), power=float(res.power[k]),
                        depth_astropy=float(res.depth[k])))
    return out


def _mad_sigma(a):
    a = a[np.isfinite(a)]
    if a.size < 5:
        return np.nan
    return float(1.4826 * np.median(np.abs(a - np.median(a))))


def folded_metrics(t_d, r, z, rap, dxr, dyr, P, t0, dur, sigma_r):
    t_d = np.asarray(t_d, "f8"); r = np.asarray(r, "f8"); z = np.asarray(z, "f8")
    dphase = ((t_d - t0) / P + 0.5) % 1.0 - 0.5
    half = dur / (2.0 * P)
    fin_r = np.isfinite(r)
    inm = fin_r & (np.abs(dphase) < half)
    outm = fin_r & (np.abs(dphase) >= half)
    m = dict(n_in=int(inm.sum()), n_out=int(outm.sum()))
    if m["n_in"] < 1 or m["n_out"] < 1 or not np.isfinite(sigma_r) or sigma_r <= 0:
        return m
    mean_in = float(r[inm].mean()); mean_out = float(r[outm].mean())
    depth = mean_out - mean_in
    snr = depth / (sigma_r * np.sqrt(1.0 / m["n_in"] + 1.0 / m["n_out"]))
    m.update(depth=float(depth), snr=float(snr), mean_in=mean_in, mean_out=mean_out)
    cycle = np.floor((t_d - t0) / P + 0.5).astype(int)
    # per-event
    ev = {}
    for c in np.unique(cycle[inm]):
        sel = inm & (cycle == c)
        ev[int(c)] = dict(n=int(sel.sum()), depth=float(mean_out - r[sel].mean()),
                          snr_event=float((mean_out - r[sel].mean()) / (sigma_r * np.sqrt(1.0 / sel.sum() + 1.0 / m["n_out"]))),
                          zmin=float(np.nanmin(z[sel])) if np.isfinite(z[sel]).any() else np.nan,
                          idx=";".join(str(int(i)) for i in np.where(sel)[0][:12]))
    m["n_events"] = len(ev)
    m["n_events_z3"] = int(sum(1 for v in ev.values() if np.isfinite(v["zmin"]) and v["zmin"] <= -3))
    m["n_events_half"] = int(sum(1 for v in ev.values() if v["depth"] >= 0.4 * depth))
    zin = z[inm]; zin = zin[np.isfinite(zin)]
    m["med_z_in"] = float(np.median(zin)) if zin.size else np.nan
    m["duty"] = float(dur / P)
    m["events_str"] = ";".join(f"{c}:n{v['n']},d{v['depth']:.3f},zmin{v['zmin']:.1f}" for c, v in sorted(ev.items()))
    m["in_idx_str"] = ";".join(str(int(i)) for i in np.where(inm)[0])
    # remove best event
    if ev:
        best_c = max(ev, key=lambda c: ev[c]["snr_event"])
        keep = inm & (cycle != best_c)
        if keep.sum() >= 1:
            d2 = mean_out - float(r[keep].mean())
            m["snr_dropbest"] = float(d2 / (sigma_r * np.sqrt(1.0 / keep.sum() + 1.0 / m["n_out"])))
            m["depth_dropbest"] = float(d2)
            m["best_event_cycle"] = int(best_c)
        else:
            m["snr_dropbest"] = 0.0; m["depth_dropbest"] = np.nan; m["best_event_cycle"] = int(best_c)
    # odd/even
    par = {}
    for p in (0, 1):
        sel = inm & ((cycle % 2) == p)
        par[p] = (int(sel.sum()), float(mean_out - r[sel].mean()) if sel.sum() else np.nan,
                  int(len([c for c in ev if c % 2 == p])))
    m["oe_n0"], m["oe_d0"], m["oe_ev0"] = par[0]
    m["oe_n1"], m["oe_d1"], m["oe_ev1"] = par[1]
    if par[0][0] >= 1 and par[1][0] >= 1:
        s0 = sigma_r * np.sqrt(1.0 / par[0][0] + 1.0 / m["n_out"])
        s1 = sigma_r * np.sqrt(1.0 / par[1][0] + 1.0 / m["n_out"])
        m["oe_diff_sig"] = float(abs(par[0][1] - par[1][1]) / np.hypot(s0, s1))
        m["oe_ratio"] = float(min(par[0][1], par[1][1]) / max(par[0][1], par[1][1])) if max(par[0][1], par[1][1]) != 0 else np.nan
    else:
        m["oe_diff_sig"] = np.nan; m["oe_ratio"] = np.nan
    # aperture
    if rap is not None:
        rap = np.asarray(rap, "f8")
        sig_ap = _mad_sigma(rap)
        ina = inm & np.isfinite(rap); outa = outm & np.isfinite(rap)
        if ina.sum() >= 1 and outa.sum() >= 1 and np.isfinite(sig_ap) and sig_ap > 0:
            dap = float(rap[outa].mean() - rap[ina].mean())
            m["depth_ap"] = dap
            m["snr_ap"] = float(dap / (sig_ap * np.sqrt(1.0 / ina.sum() + 1.0 / outa.sum())))
            m["ap_ratio"] = float(dap / depth) if depth != 0 else np.nan
    # sine test: out-of-eclipse phase bins
    phase01 = (dphase + 0.5)  # 0..1 with eclipse centred at 0.5? dphase in [-.5,.5), eclipse at 0
    # use bins in dphase: eclipse |dphase|<half excluded by bin overlap test
    edges = np.linspace(-0.5, 0.5, 11)
    meds = []
    for b in range(10):
        lo, hi = edges[b], edges[b + 1]
        if lo < half and hi > -half:  # bin overlaps eclipse zone
            continue
        sel = outm & (dphase >= lo) & (dphase < hi)
        if sel.sum() >= 3:
            meds.append(float(np.median(r[sel])))
    m["sine_range"] = float(max(meds) - min(meds)) if len(meds) >= 2 else np.nan
    m["sine_frac"] = float(m["sine_range"] / depth) if (np.isfinite(m.get("sine_range", np.nan)) and depth) else np.nan
    # centroid
    for name, arr in (("dx", dxr), ("dy", dyr)):
        if arr is None:
            m[f"c{name}_sig"] = np.nan; m[f"c{name}"] = np.nan; continue
        arr = np.asarray(arr, "f8")
        si = inm & np.isfinite(arr); so = outm & np.isfinite(arr)
        if si.sum() >= 1 and so.sum() >= 5:
            medb = float(np.median(arr[so])); madb = _mad_sigma(arr[so])
            sh = float(np.median(arr[si]) - medb)
            err = 1.2533 * madb * np.sqrt(1.0 / si.sum() + 1.0 / so.sum()) if madb and madb > 0 else np.nan
            m[f"c{name}"] = sh
            m[f"c{name}_sig"] = float(sh / err) if err and np.isfinite(err) else np.nan
        else:
            m[f"c{name}"] = np.nan; m[f"c{name}_sig"] = np.nan
    return m


def passes_fold(m, src="m13"):
    """RULES s4 catalogue cuts 1-9 (+ Amendment A1 event/in-point guards).
    Returns (ok, stage)."""
    if not (np.isfinite(m.get("snr", np.nan)) and m["snr"] >= 10):
        return False, "snr"
    if not (np.isfinite(m.get("depth", np.nan)) and m["depth"] >= 0.10):
        return False, "depth"
    nin_req = 8 if src == "m13" else 3
    if not (m.get("n_in", 0) >= nin_req):
        return False, "n_in"
    # A1: >=3 events, or >=2 events with many in-eclipse points (long-P case)
    ev_ok = (m.get("n_events_z3", 0) >= 3) or (m.get("n_events_z3", 0) >= 2 and m.get("n_in", 0) >= 25)
    if src != "m13":
        ev_ok = m.get("n_events_z3", 0) >= 2
    if not ev_ok:
        return False, "events"
    if not (m.get("n_events_half", 0) >= min(3, m.get("n_events_z3", 0))):
        return False, "events_half"
    medz_req = -2.0 if src == "m13" else -1.5
    if not (np.isfinite(m.get("med_z_in", np.nan)) and m["med_z_in"] <= medz_req):
        return False, "med_z_in"
    if not (np.isfinite(m.get("duty", np.nan)) and m["duty"] <= 0.30):
        return False, "duty"
    if not (np.isfinite(m.get("snr_dropbest", np.nan)) and m["snr_dropbest"] >= 7):
        return False, "dropbest"
    if m.get("oe_ev0", 0) >= 2 and m.get("oe_ev1", 0) >= 2:
        if not (np.isfinite(m.get("oe_diff_sig", np.nan)) and m["oe_diff_sig"] < 3 and np.isfinite(m.get("oe_ratio", np.nan)) and 0.5 <= m["oe_ratio"] <= 2.0):
            return False, "oddeven"
    if not (np.isfinite(m.get("snr_ap", np.nan)) and m["snr_ap"] >= 5 and np.isfinite(m.get("ap_ratio", np.nan)) and 0.4 <= m["ap_ratio"] <= 2.5):
        return False, "aperture"
    if not (np.isfinite(m.get("sine_frac", np.nan)) and m["sine_frac"] < 0.5):
        return False, "sine"
    if np.isfinite(m.get("cdx_sig", np.nan)) and np.isfinite(m.get("cdy_sig", np.nan)):
        if not (abs(m["cdx_sig"]) < 3 and abs(m["cdy_sig"]) < 3 and abs(m.get("cdx", 99)) < 0.25 and abs(m.get("cdy", 99)) < 0.25):
            return False, "centroid"
    return True, "pass"


M13_BANDS = [(0.03, 0.12, [0.003, 0.006, 0.012, 0.025]),
             (0.12, 0.35, [0.003, 0.006, 0.012, 0.025, 0.05]),
             (0.35, 0.75, [0.006, 0.012, 0.025, 0.05, 0.10])]
BULGE_BANDS = [(0.03, 0.21, [0.003, 0.006, 0.012, 0.025])]
