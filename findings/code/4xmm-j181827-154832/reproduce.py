#!/usr/bin/env python3
"""Recompute every timing number quoted in this finding from the attached tables.

Usage: python3 reproduce.py [--trials 100000] [--figure figure.webp]
Needs NumPy. The figure also needs Matplotlib and Pillow.

events.csv    visit, camera, source (1 = source aperture, 0 = background region), seconds, keV
exposure.csv  live intervals per camera; alpha = source area / background area
visits.csv    zero point of the clock for each visit (MJD, TDB, solar-system barycentre)
config.json   energy band, discovery visits, comparison visits and search range

Statistic. For a trial period P the net pulsed sum is
    A = sum_source exp(i phi) - alpha * sum_background exp(i phi) - N_net * <exp(i phi)>_live
and power = 2|A|^2 / (N_source + alpha^2 N_background). Pure counting noise gives a mean power of 2.
The pulse semi-amplitude is 2|A| / N_net.
"""
import argparse, csv, json
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
CFG = json.loads((HERE / "config.json").read_text())


def table(name):
    with open(HERE / name) as f:
        return list(csv.DictReader(f))


def load():
    t0 = {r["visit"]: (float(r["t0_mjd_tdb"]) - 50000) * 86400 for r in table("visits.csv")}
    dates = {r["visit"]: r["date"] for r in table("visits.csv")}
    parts = {}
    for r in table("exposure.csv"):
        p = parts.setdefault((r["visit"], r["camera"]), dict(x=[], ev=[], alpha=float(r["alpha"])))
        p["x"].append((float(r["start_s"]) + t0[r["visit"]], float(r["stop_s"]) + t0[r["visit"]], float(r["live_s"])))
    for r in table("events.csv"):
        parts[r["visit"], r["camera"]]["ev"].append(
            (float(r["t_s"]) + t0[r["visit"]], float(r["energy_keV"]), int(r["source"])))
    for p in parts.values():
        p["x"], p["ev"] = np.array(p["x"]), np.array(p["ev"])
    return parts, dates


PARTS, DATES = load()


def vectors(visits, band=None, cameras=None, window=None):
    """Event times, weights (+1 or -alpha) and live intervals for a group of visits."""
    lo, hi = band or CFG["band_keV"]
    t, w, live = [], [], []
    for (visit, cam), p in PARTS.items():
        if visit not in visits or (cameras and cam not in cameras):
            continue
        ev, x = p["ev"], p["x"]
        k = (ev[:, 1] >= lo) & (ev[:, 1] < hi)
        if window:
            k &= (ev[:, 0] >= window[0]) & (ev[:, 0] < window[1])
            x = x[(x[:, 0] >= window[0]) & (x[:, 0] < window[1])]
        wt = np.where(ev[k, 2] == 1, 1.0, -p["alpha"])
        t.append(ev[k, 0]); w.append(wt)
        live.append(np.column_stack([x[:, 0], x[:, 1], x[:, 2] / x[:, 2].sum() * wt.sum(), x[:, 2]]))
    return np.concatenate(t), np.concatenate(w), np.vstack(live)


def phasor(t, P):
    return np.exp(2j * np.pi * np.asarray(t) / P)


def measure(data, P):
    """Fixed-period measurement. The third live column is the net count expected in each interval."""
    t, w, x = data
    mid, width = x[:, :2].mean(1), x[:, 1] - x[:, 0]
    A = w @ phasor(t, P) - x[:, 2] @ (phasor(mid, P) * np.sinc(width / P))
    var, net = (w**2).sum(), w.sum()
    out = dict(source=int((w > 0).sum()), background=round(float(-w[w < 0].sum()), 1), net=round(float(net), 1),
               power=2 * abs(A)**2 / var, phase=np.angle(A) / (2 * np.pi) % 1,
               phase_err=np.sqrt(var / 2) / (2 * np.pi * abs(A)))
    if net > 0:
        out.update(semi_amplitude=2 * abs(A) / net, semi_amplitude_err=np.sqrt(2 * var) / net)
    return out


def scan(data, periods):
    """Power on a period grid. Live-time gaps are included in every trial."""
    t, w, x = data
    ref = t.mean(); out = np.empty(len(periods)); var = (w**2).sum()
    mid, width = x[:, :2].mean(1) - ref, x[:, 1] - x[:, 0]
    for i in range(0, len(periods), 200):
        f = 1 / periods[i:i + 200, None]
        a = np.exp(2j * np.pi * f * (t - ref)) @ w - (np.exp(2j * np.pi * f * mid) * np.sinc(f * width)) @ x[:, 2]
        out[i:i + 200] = 2 * abs(a)**2 / var
    return out


def best(data, P0, half):
    """Refine a peak and return it with the interval where power falls by 1 (about one sigma)."""
    step = P0**2 / np.ptp(data[0]) / 400
    grid = np.arange(P0 - half, P0 + half, step); z = scan(data, grid); i = z.argmax()
    lo, hi = np.flatnonzero(z[:i] < z[i] - 1), np.flatnonzero(z[i:] < z[i] - 1)
    return dict(period=grid[i], power=z[i], low=grid[lo[-1]] if len(lo) else None, high=grid[i + hi[0]] if len(hi) else None)


def joint(visits, P0, half):
    """Constant period that maximises the sum of single-visit powers. No cycle count is assumed between visits."""
    grid = np.linspace(P0 - half, P0 + half, 2001); z = sum(scan(vectors([v]), grid) for v in visits)
    k = grid[z > z.max() - 1]
    return dict(period=grid[z.argmax()], sum_power=z.max(), low=k.min(), high=k.max())


def rotate(visits, P, cycles, trials, rng):
    """Null test: give every block of `cycles` cycles a random phase, all cameras together."""
    null, total = np.zeros(trials), 0.0
    for v in visits:
        t, w, x = vectors([v])
        # Split live intervals so that each piece belongs to one block.
        n = np.maximum(1, np.ceil((x[:, 1] - x[:, 0]) / (P / 8)).astype(int))
        frac = (np.arange(n.sum()) - np.repeat(np.cumsum(n) - n, n) + .5) / np.repeat(n, n)
        xt = np.repeat(x[:, 0], n) + frac * np.repeat(x[:, 1] - x[:, 0], n)
        xw = np.repeat(x[:, 2] / n, n) * np.sinc(np.repeat((x[:, 1] - x[:, 0]) / n, n) / P)
        tt, ww = np.r_[t, xt], np.r_[w, -xw]
        b = ((tt - tt.min()) // (cycles * P)).astype(int); v1 = ww * phasor(tt, P)
        s = np.bincount(b, v1.real) + 1j * np.bincount(b, v1.imag); s = s[abs(s) > 1e-9]
        var = (w**2).sum(); total += 2 * abs(s.sum())**2 / var
        for i in range(0, trials, 5000):
            k = min(5000, trials - i)
            null[i:i + k] += 2 * abs(np.exp(2j * np.pi * rng.random((k, len(s)))) @ s)**2 / var
    hits = int((null >= total).sum())
    return dict(block_cycles=cycles, sum_power=total, trials=trials, exceed=hits, p=(hits + 1) / (trials + 1))


def fold(visits, P, bins, aligned=False, band=None):
    """Background-subtracted, live-time corrected profile relative to its mean rate."""
    c, b2, e = np.zeros(bins), np.zeros(bins), np.zeros(bins)
    for v in ([list(visits)] if not aligned else [[v] for v in visits]):
        d = vectors(v, band); t, w, x = d
        zero = measure(d, P)["phase"] * P
        q = (((t - zero) / P + .5) % 1 * bins).astype(int)
        c += np.bincount(q, w, bins); b2 += np.bincount(q, w**2, bins)
        n = np.maximum(1, np.ceil((x[:, 1] - x[:, 0]) / (P / 200)).astype(int))
        frac = (np.arange(n.sum()) - np.repeat(np.cumsum(n) - n, n) + .5) / np.repeat(n, n)
        xt = np.repeat(x[:, 0], n) + frac * np.repeat(x[:, 1] - x[:, 0], n)
        q = (((xt - zero) / P + .5) % 1 * bins).astype(int)
        e += np.bincount(q, np.repeat(x[:, 2] / n, n), bins)
    phase = (np.arange(bins) + .5) / bins - .5
    return np.column_stack([phase, c / e, np.sqrt(b2) / e])


def main():
    a = argparse.ArgumentParser(); a.add_argument("--trials", type=int, default=100000); a.add_argument("--figure")
    a = a.parse_args(); rng = np.random.default_rng(20261221)
    disc, other = CFG["discovery"], CFG["comparison"]
    D = vectors(disc); res = {}
    fit = best(D, CFG["period_s"], CFG["refine_s"]); P = fit["period"]
    res["discovery"] = dict(visits=disc, elapsed_s=float(np.ptp(D[0])), cycles=float(np.ptp(D[0]) / P), **fit, **{
        k: v for k, v in measure(D, P).items() if k != "power"})
    lo, hi = CFG["scan_s"]
    step = lo**2 / np.ptp(D[0]) / 5
    grid = 1 / np.arange(1 / hi, 1 / lo, step / lo**2); z = scan(D, grid)
    off = abs(1 / grid - 1 / P) > 5 / np.ptp(D[0])
    res["scan"] = dict(range_s=[lo, hi], trials=len(grid), highest_s=grid[z.argmax()], highest_power=z.max(),
                       next_power=z[off].max(), next_s=grid[off][z[off].argmax()], off_peak_median=np.median(z[off]),
                       noise_median=2 * np.log(2))
    bg = [(t[w < 0], -w[w < 0]) for t, w, _ in [D]][0]
    X = D[2]; share = X[:, 3] / X[:, 3].sum()
    A = phasor(bg[0], P).sum() - len(bg[0]) * (share @ (phasor(X[:, :2].mean(1), P) * np.sinc((X[:, 1] - X[:, 0]) / P)))
    res["background_only_power"] = 2 * abs(A)**2 / max(1, len(bg[0]))
    cams = sorted({c for v, c in PARTS if v in disc})
    if len(cams) > 1:
        res["cameras"] = {c: measure(vectors(disc, cameras=[c]), P) for c in cams}
    t = D[0]; cut = (t.min() + t.max()) / 2
    res["halves"] = [measure(vectors(disc, window=h), P) for h in [(t.min() - 1, cut), (cut, t.max() + 1)]]
    res["bands"] = {f"{l:g}-{h:g}": measure(vectors(disc, band=(l, h)), P) for l, h in CFG["sub_bands"]}
    res["multiples"] = {k: measure(D, P * f)["power"] for k, f in [("2P", 2), ("P/2", .5), ("P/3", 1 / 3)]}
    if other:
        res["comparison"] = {v: dict(date=DATES[v], **measure(vectors([v]), P)) for v in other}
        res["comparison_null"] = [rotate(other, P, n, a.trials, rng) for n in CFG["blocks"]]
        res["local_peaks"] = {v: best(vectors([v]), P, min(.45 * P**2 / np.ptp(vectors([v])[0]), .1 * P)) for v in other}
        res["all_visits"] = joint(disc + other, P, CFG["refine_s"])
    res["excluded_low_count"] = {v: measure(vectors([v]), P) for v in CFG.get("low_count", [])}
    prof = fold(disc, P, CFG["bins"])
    res["profile"] = prof.round(4).tolist()
    if other:
        res["comparison_profile"] = fold(other, P, CFG["bins"], aligned=True).round(4).tolist()

    def tidy(x):
        if isinstance(x, dict): return {k: tidy(v) for k, v in x.items()}
        if isinstance(x, (list, tuple)): return [tidy(v) for v in x]
        return float(f"{x:.9g}") if isinstance(x, (float, np.floating)) else int(x) if isinstance(x, np.integer) else x
    res = tidy(res)
    (HERE / "results.json").write_text(json.dumps(res, indent=1) + "\n")
    print(json.dumps({k: v for k, v in res.items() if "profile" not in k}, indent=1))
    if a.figure:
        from figure import draw
        draw(a.figure, CFG, res, grid, z)


if __name__ == "__main__":
    main()
