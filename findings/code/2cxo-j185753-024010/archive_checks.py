#!/usr/bin/env python3
"""Fixed-period tests of J185753 in ASCA, Swift and Chandra data taken at other times.

Usage: python3 archive_checks.py [--trials 200000]
Needs NumPy and results.json from reproduce.py. The quoted tests use 305.4041925 s, the period fitted
to the first Suzaku extraction and fixed before these data were tested. The same tests at the period
from reproduce.py are listed as a sensitivity check only. Counts are held fixed. Null arrival times follow the live windows, so gaps are handled exactly.
"""
import argparse, csv, json
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
FIXED = 305.4041925300934
P = FIXED
rng = np.random.default_rng(20261222)


def table(name):
    with open(HERE / name) as f:
        return list(csv.DictReader(f))


T0 = {r["visit"]: (float(r["t0_mjd_tdb"]) - 50000) * 86400 for r in table("archive_visits.csv")}
DATE = {r["visit"]: r["date"] for r in table("archive_visits.csv")}
EV, WIN = {}, {}
for r in table("archive_events.csv"):
    EV.setdefault((r["mission"], r["visit"], r["camera"]), []).append(
        (float(r["t_s"]) + T0[r["visit"]], float(r["energy_keV"]), float(r["radius_arcsec"])))
for r in table("archive_windows.csv"):
    WIN.setdefault((r["mission"], r["visit"], r["camera"]), []).append(
        (float(r["start_s"]) + T0[r["visit"]], float(r["stop_s"]) + T0[r["visit"]], float(r["weighted_live_s"])))


def rot(t):
    return np.exp(2j * np.pi * t / P)


def tail(value, null):
    return (int((null >= value - 1e-9).sum()) + 1) / (len(null) + 1)


def visits(trials):
    """Swift and Chandra: counts are spread over windows in proportion to weighted live time."""
    out, total, null, sum_z, sum_null = {}, {}, {}, {}, {}
    for key, ev in EV.items():
        mission, visit, _ = key
        if mission == "ASCA":
            continue
        t = np.array(ev)[:, 0]; w = np.array(WIN[key]); n = len(t); q = w[:, 2] / w[:, 2].sum()
        mean = q @ (rot(w[:, :2].mean(1)) * np.sinc((w[:, 1] - w[:, 0]) / P))
        a = rot(t).sum() - n * mean; s = np.empty(trials, complex)
        for i in range(0, trials, 5000):
            j = rng.choice(len(w), (5000, n), p=q)
            s[i:i + 5000] = rot(w[j, 0] + (w[j, 1] - w[j, 0]) * rng.random(j.shape)).sum(1) - n * mean
        groups = ["Chandra 2007"] if mission == "Chandra" else ["Swift all"] + (
            ["Swift March 2007"] if DATE[visit].startswith("2007") else ["Swift 2008-2023"])
        for g in groups:
            total[g] = total.get(g, 0) + a; null[g] = null.get(g, 0) + s; out[g] = out.get(g, 0) + n
            sum_z[g] = sum_z.get(g, 0) + 2 * abs(a)**2 / n; sum_null[g] = sum_null.get(g, 0) + 2 * abs(s)**2 / n
    return {g: dict(counts=n, coherent_power=2 * abs(total[g])**2 / n, p_coherent=tail(abs(total[g]), abs(null[g])),
                    sum_of_visit_powers=sum_z[g], p_sum=tail(sum_z[g], sum_null[g])) for g, n in out.items()}


def asca(trials):
    """ASCA GIS: best of 20 aperture and energy choices, with that choice included in the null."""
    cuts = [(r, a, b) for r in (75, 100, 120, 150, 180) for a, b in ((1, 10), (2, 10), (1, 4), (4, 10))]
    rows, lim = [], []
    for key, ev in EV.items():
        if key[0] != "ASCA":
            continue
        ev, w = np.array(ev), np.array(WIN[key]); j = np.searchsorted(w[:, 1], ev[:, 0]); rows.append(ev); lim.append(w[j, :2])
    ev, lim = np.vstack(rows), np.vstack(lim); lo, width = lim[:, 0], lim[:, 1] - lim[:, 0]
    m = np.stack([(ev[:, 2] < r) & (ev[:, 1] >= a) & (ev[:, 1] <= b) for r, a, b in cuts], 1).astype(float)
    mean = np.sinc(width / P) * rot(lo + width / 2); n = m.sum(0)
    z = 2 * abs((rot(ev[:, 0]) - mean) @ m)**2 / n
    null = np.vstack([2 * abs((rot(lo + width * rng.random((500, len(lo)))) - mean) @ m)**2 / n for _ in range(trials // 500)])
    k = z.argmax()
    return dict(best_radius_arcsec=cuts[k][0], best_band_keV=cuts[k][1:], counts=int(n[k]), power=z[k],
                p_this_cut=tail(z[k], null[:, k]), p_best_of_20=tail(z[k], null.max(1)), trials=len(null))


if __name__ == "__main__":
    a = argparse.ArgumentParser(); a.add_argument("--trials", type=int, default=200000); a = a.parse_args()
    res = {}
    for label, P in [("quoted", FIXED), ("sensitivity", json.loads((HERE / "results.json").read_text())["discovery"]["period"])]:
        res[label] = dict(period_s=P, trials=a.trials, ASCA_1998=asca(a.trials * 5), **visits(a.trials))
    res = json.loads(json.dumps(res), parse_float=lambda x: float(f"{float(x):.6g}"))
    (HERE / "archive_results.json").write_text(json.dumps(res, indent=1) + "\n")
    print(json.dumps(res, indent=1))
