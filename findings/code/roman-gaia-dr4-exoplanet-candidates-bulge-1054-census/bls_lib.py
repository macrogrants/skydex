# Copied read-only from code/muse_bulgetransit/bls_lib.py (2026-12-13); see RULES s5.
"""BLS transit pipeline for muse_bulgetransit (RULES frozen 2026-12-13T01:39Z).
Box code adapted from muse_eclipse/bls_lib.py (itself from muse_occulters);
folded metrics extended with shoulder + z2 events per RULES s3.
Sign: dip pipeline on (z,r); callers pass -z/-r for inverted control.
"""
import numpy as np

def _cs0(a):
    return np.concatenate([np.zeros((a.shape[0], 1), a.dtype), np.cumsum(a, axis=1)], axis=1)

def best_box_ext(z, t_h, Ws, clip=30.0):
    n, ne = z.shape
    valid = np.isfinite(z)
    zc = np.clip(-np.nan_to_num(z), -clip, clip); zc[~valid] = 0.0
    cs = _cs0(zc); cv = _cs0(valid.astype("f4"))
    med_dt = np.median(np.diff(t_h)) if ne > 1 else 1.0
    Sbest = np.full(n, -np.inf, "f4"); Wbest = np.zeros(n, "i2"); Ibest = np.full(n, -1, "i4")
    for W in Ws:
        if ne < W: continue
        ssum = cs[:, W:] - cs[:, :-W]; nval = cv[:, W:] - cv[:, :-W]
        S = ssum / np.sqrt(float(W)); S[nval < W] = -np.inf
        if W > 1:
            span = t_h[W - 1:] - t_h[:ne - W + 1]
            bad = span > (W + 1) * 3.0 * med_dt
            if bad.any(): S[:, bad] = -np.inf
        k = S.argmax(1); v = S[np.arange(n), k]
        upd = v > Sbest; Sbest[upd] = v[upd]; Wbest[upd] = W; Ibest[upd] = k[upd]
    return Sbest, Wbest, Ibest

def depth_at(rrow, i0, W, win=30):
    ne = len(rrow); lo = max(0, i0 - win); hi = min(ne, i0 + W + win)
    inn = rrow[i0:i0 + W]; inn = inn[np.isfinite(inn)]
    out_idx = np.concatenate([np.arange(lo, i0), np.arange(i0 + W, hi)]) if hi > lo else np.array([], int)
    outv = rrow[out_idx]; outv = outv[np.isfinite(outv)]
    if inn.size == 0 or outv.size == 0: return np.nan
    return float(-(inn.mean() - np.median(outv)))

def distinct_windows(zrow, t_h, Ws, Smin, maxwin=5):
    ne = len(zrow); valid0 = np.isfinite(zrow)
    zc0 = np.clip(-np.nan_to_num(zrow), -30, 30); zc0[~valid0] = 0.0
    med_dt = np.median(np.diff(t_h)) if ne > 1 else 1.0
    masked = np.zeros(ne, bool); wins = []
    for _ in range(maxwin):
        valid = valid0 & ~masked; zc = np.where(valid, zc0, 0.0)
        cs = np.concatenate([[0.0], np.cumsum(zc)]); cv = np.concatenate([[0.0], np.cumsum(valid.astype("f8"))])
        best = (-np.inf, -1, 0)
        for W in Ws:
            if ne < W: continue
            S = (cs[W:] - cs[:-W]) / np.sqrt(float(W)); nv = cv[W:] - cv[:-W]; S[nv < W] = -np.inf
            if W > 1:
                span = t_h[W - 1:] - t_h[:ne - W + 1]; S[span > (W + 1) * 3.0 * med_dt] = -np.inf
            k = int(np.argmax(S))
            if S[k] > best[0]: best = (float(S[k]), k, W)
        if not np.isfinite(best[0]) or best[0] < Smin: break
        S, i0, W = best; wins.append((int(i0), int(W), float(S)))
        lo = max(0, i0 - (W + 2)); hi = min(ne, i0 + W + (W + 2)); masked[lo:hi] = True
    return wins

# RULES s2: one band, periods 0.035-0.20 d, durations below; df=0.01/T in bls_best
BAND = [(0.035, 0.20, [0.002, 0.004, 0.008, 0.012])]

def bls_best(t_d, y, dy_const, bands=BAND):
    from astropy.timeseries import BoxLeastSquares
    t_d = np.asarray(t_d, "f8"); y = np.asarray(y, "f8")
    good = np.isfinite(y) & np.isfinite(t_d); t = t_d[good]; yy = y[good]
    if len(t) < 10: return []
    T = float(t.max() - t.min())
    if T <= 0: return []
    bls = BoxLeastSquares(t, yy, dy=np.full(len(t), float(dy_const)))
    out = []; df = 0.01 / T
    for plo, phi, durs in bands:
        freq = np.arange(1.0 / phi, 1.0 / plo + 0.5 * df, df); periods = 1.0 / freq
        try: res = bls.power(periods, list(durs))
        except Exception: continue
        k = int(np.argmax(res.power))
        out.append(dict(period=float(res.period[k]), duration=float(res.duration[k]),
                        transit_time=float(res.transit_time[k]), power=float(res.power[k]),
                        depth_astropy=float(res.depth[k])))
    return out

def _mad_sigma(a):
    a = a[np.isfinite(a)]
    if a.size < 5: return np.nan
    return float(1.4826 * np.median(np.abs(a - np.median(a))))

def folded_metrics(t_d, r, z, rap, dxr, dyr, P, t0, dur, sigma_r):
    t_d = np.asarray(t_d, "f8"); r = np.asarray(r, "f8"); z = np.asarray(z, "f8")
    dphase = ((t_d - t0) / P + 0.5) % 1.0 - 0.5
    half = dur / (2.0 * P); fin_r = np.isfinite(r)
    inm = fin_r & (np.abs(dphase) < half); outm = fin_r & (np.abs(dphase) >= half)
    m = dict(n_in=int(inm.sum()), n_out=int(outm.sum()))
    if m["n_in"] < 1 or m["n_out"] < 1 or not np.isfinite(sigma_r) or sigma_r <= 0: return m
    mean_in = float(r[inm].mean()); mean_out = float(r[outm].mean()); depth = mean_out - mean_in
    snr = depth / (sigma_r * np.sqrt(1.0 / m["n_in"] + 1.0 / m["n_out"]))
    m.update(depth=float(depth), snr=float(snr), mean_in=mean_in, mean_out=mean_out)
    cycle = np.floor((t_d - t0) / P + 0.5).astype(int); ev = {}
    for c in np.unique(cycle[inm]):
        sel = inm & (cycle == c)
        ev[int(c)] = dict(n=int(sel.sum()), depth=float(mean_out - r[sel].mean()),
                          snr_event=float((mean_out - r[sel].mean()) / (sigma_r * np.sqrt(1.0 / sel.sum() + 1.0 / m["n_out"]))),
                          zmin=float(np.nanmin(z[sel])) if np.isfinite(z[sel]).any() else np.nan)
    m["n_events"] = len(ev)
    m["n_events_z3"] = int(sum(1 for v in ev.values() if np.isfinite(v["zmin"]) and v["zmin"] <= -3))
    m["n_events_z2"] = int(sum(1 for v in ev.values() if np.isfinite(v["zmin"]) and v["zmin"] <= -2))
    m["n_events_half"] = int(sum(1 for v in ev.values() if v["depth"] >= 0.4 * depth))
    zin = z[inm]; zin = zin[np.isfinite(zin)]; m["med_z_in"] = float(np.median(zin)) if zin.size else np.nan
    m["duty"] = float(dur / P)
    m["events_str"] = ";".join(f"{c}:n{v[chr(110)]},d{v[chr(100)+chr(101)+chr(112)+chr(116)+chr(104)]:.3f},zmin{v[chr(122)+chr(109)+chr(105)+chr(110)]:.1f}" for c, v in sorted(ev.items()))
    m["in_idx_str"] = ";".join(str(int(i)) for i in np.where(inm)[0])
    if ev:
        best_c = max(ev, key=lambda c: ev[c]["snr_event"]); keep = inm & (cycle != best_c)
        if keep.sum() >= 1:
            d2 = mean_out - float(r[keep].mean())
            m["snr_dropbest"] = float(d2 / (sigma_r * np.sqrt(1.0 / keep.sum() + 1.0 / m["n_out"])))
            m["depth_dropbest"] = float(d2); m["best_event_cycle"] = int(best_c)
        else:
            m["snr_dropbest"] = 0.0; m["depth_dropbest"] = np.nan; m["best_event_cycle"] = int(best_c)
    par = {}
    for p in (0, 1):
        sel = inm & ((cycle % 2) == p)
        par[p] = (int(sel.sum()), float(mean_out - r[sel].mean()) if sel.sum() else np.nan, int(len([c for c in ev if c % 2 == p])))
    m["oe_n0"], m["oe_d0"], m["oe_ev0"] = par[0]; m["oe_n1"], m["oe_d1"], m["oe_ev1"] = par[1]
    if par[0][0] >= 1 and par[1][0] >= 1:
        s0 = sigma_r * np.sqrt(1.0 / par[0][0] + 1.0 / m["n_out"]); s1 = sigma_r * np.sqrt(1.0 / par[1][0] + 1.0 / m["n_out"])
        m["oe_diff_sig"] = float(abs(par[0][1] - par[1][1]) / np.hypot(s0, s1))
        m["oe_ratio"] = float(min(par[0][1], par[1][1]) / max(par[0][1], par[1][1])) if max(par[0][1], par[1][1]) != 0 else np.nan
    else:
        m["oe_diff_sig"] = np.nan; m["oe_ratio"] = np.nan
    if rap is not None:
        rap = np.asarray(rap, "f8"); sig_ap = _mad_sigma(rap)
        ina = inm & np.isfinite(rap); outa = outm & np.isfinite(rap)
        if ina.sum() >= 1 and outa.sum() >= 1 and np.isfinite(sig_ap) and sig_ap > 0:
            dap = float(rap[outa].mean() - rap[ina].mean()); m["depth_ap"] = dap
            m["snr_ap"] = float(dap / (sig_ap * np.sqrt(1.0 / ina.sum() + 1.0 / outa.sum())))
            m["ap_ratio"] = float(dap / depth) if depth != 0 else np.nan
    # shoulders (RULES s3.9)
    shm = fin_r & (np.abs(dphase) >= half) & (np.abs(dphase) < half + dur / P)
    m["shoulder_n"] = int(shm.sum())
    m["shoulder_depth"] = float(mean_out - r[shm].mean()) if shm.sum() >= 1 else np.nan
    m["shoulder_frac"] = float(m["shoulder_depth"] / depth) if (shm.sum() >= 1 and depth) else np.nan
    edges = np.linspace(-0.5, 0.5, 11); meds = []
    for b in range(10):
        lo, hi = edges[b], edges[b + 1]
        if lo < half and hi > -half: continue
        sel = outm & (dphase >= lo) & (dphase < hi)
        if sel.sum() >= 3: meds.append(float(np.median(r[sel])))
    m["sine_range"] = float(max(meds) - min(meds)) if len(meds) >= 2 else np.nan
    m["sine_frac"] = float(m["sine_range"] / depth) if (np.isfinite(m.get("sine_range", np.nan)) and depth) else np.nan
    for name, arr in (("dx", dxr), ("dy", dyr)):
        if arr is None: m[f"c{name}_sig"] = np.nan; m[f"c{name}"] = np.nan; continue
        arr = np.asarray(arr, "f8"); si = inm & np.isfinite(arr); so = outm & np.isfinite(arr)
        if si.sum() >= 1 and so.sum() >= 5:
            medb = float(np.median(arr[so])); madb = _mad_sigma(arr[so]); sh = float(np.median(arr[si]) - medb)
            err = 1.2533 * madb * np.sqrt(1.0 / si.sum() + 1.0 / so.sum()) if madb and madb > 0 else np.nan
            m[f"c{name}"] = sh; m[f"c{name}_sig"] = float(sh / err) if err and np.isfinite(err) else np.nan
        else: m[f"c{name}"] = np.nan; m[f"c{name}_sig"] = np.nan
    return m

def passes_fold(m, P=None, block_spacing=None):
    """RULES s3 cuts 1-13 (catalogue part; pixel is s3.14/s5). Returns (ok, stage)."""
    if not (np.isfinite(m.get("snr", np.nan)) and m["snr"] >= 8.0): return False, "snr"
    if not (np.isfinite(m.get("depth", np.nan)) and 0.005 <= m["depth"] <= 0.055): return False, "depth"
    if not (m.get("n_in", 0) >= 4): return False, "n_in"
    if not (m.get("n_events_z2", 0) >= 2): return False, "events_z2"
    if not (m.get("n_events_half", 0) >= 2): return False, "events_half"
    if not (np.isfinite(m.get("med_z_in", np.nan)) and m["med_z_in"] <= -1.0): return False, "med_z_in"
    if not (np.isfinite(m.get("duty", np.nan)) and m["duty"] <= 0.25): return False, "duty"
    if not (np.isfinite(m.get("snr_dropbest", np.nan)) and m["snr_dropbest"] >= 5.0): return False, "dropbest"
    if m.get("oe_ev0", 0) >= 2 and m.get("oe_ev1", 0) >= 2:
        if not (np.isfinite(m.get("oe_diff_sig", np.nan)) and m["oe_diff_sig"] < 3 and np.isfinite(m.get("oe_ratio", np.nan)) and 0.5 <= m["oe_ratio"] <= 2.0): return False, "oddeven"
    if not (np.isfinite(m.get("snr_ap", np.nan)) and m["snr_ap"] >= 4.0 and np.isfinite(m.get("ap_ratio", np.nan)) and 0.4 <= m["ap_ratio"] <= 2.5): return False, "aperture"
    if not (np.isfinite(m.get("sine_frac", np.nan)) and m["sine_frac"] < 0.75): return False, "sine"
    if m.get("shoulder_n", 0) >= 2:
        if not (np.isfinite(m.get("shoulder_frac", np.nan)) and m["shoulder_frac"] < 0.5): return False, "shoulder"
    for ax in ("cdx", "cdy"):
        if not (np.isfinite(m.get(ax+"_sig", np.nan)) and abs(m[ax+"_sig"]) < 3 and np.isfinite(m.get(ax, np.nan)) and abs(m[ax]) < 0.25): return False, "centroid_"+ax
    if P is not None and block_spacing and np.isfinite(block_spacing) and block_spacing > 0:
        for k in range(1, 7):
            if abs(P - k * block_spacing) / (k * block_spacing) < 0.01: return False, "alias_block"
    return True, "pass"
