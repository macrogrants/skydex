#!/usr/bin/env python3
"""Does a planted pure triangle (f = 1) that the statistic detects (z >= 5) survive the lane's own vetting rules? Plants triangles of planted SNR 500, 1500 and
3000 in the Q5-Q8 cache noise (the power-map design), computes z, then the rules of scripts/vet_candidates.py that could explain a star away: per-event template-score
scatter (spot rule, chi2_red > spot_scatter^2), secondary at phase 0.5 (> secondary_sigma), odd-even depth (> odd_even_sigma), and the all-phase secondary scan of
scripts/revise_vetting.py (> 5 sigma here; the scan maximises over phases). Writes results/injection_vetting_survival.json.
usage: injection_vetting_survival.py N_PER_SNR"""
import json, os, sys
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "scripts"), os.environ.get("LANEKIT_HOME", "")]
from lane import pipeline as P, transit as T  # noqa: E402
import revise_vetting as RV  # noqa: E402
TH = P.TH
n = int(sys.argv[1]) if len(sys.argv) > 1 else 10
rows = []
for snr in (500.0, 1500.0, 3000.0):
    for j in range(n):
        rng = np.random.default_rng(910_000 + int(snr) * 7 + j)
        p = P._plant(rng, 1.0, snr=snr, kind="triangle")
        t, f, per, t0, dur, depth = p["t"], p["f"], p["per"], p["t0"], p["dur"], p["depth"]
        r = P.star_z(t, f, per, t0, dur, depth, seed=int(p["kid"]))
        if r is None:
            rows.append({"snr": snr, "j": j, "z": None}); continue
        a = T.analyse(t, f, per, t0, dur, depth)
        evs = T.events(t, f, per, t0, dur)
        tm = r["template"]
        es = np.array([T.shape_scores(e["x"], e["y"], a["sig"], a["theta"], per)[tm] for e in evs])
        chi2r = float(np.sum((es - es.mean()) ** 2) / max(len(es) - 1, 1)) if len(es) > 2 else None
        x2 = ((t - (t0 + 0.5 * per) + per / 2) % per) - per / 2
        inn = np.abs(x2) < 0.4 * dur; ref = (np.abs(x2) > 0.8 * dur) & (np.abs(x2) < 2.5 * dur)
        sec = float((np.mean(f[ref]) - np.mean(f[inn])) / (np.std(f[ref]) / np.sqrt(max(inn.sum(), 1)))) if inn.sum() > 5 and ref.sum() > 20 else None
        n0 = np.round((t - t0) / per).astype(int); xx = t - (t0 + n0 * per)
        d = []
        for par in (0, 1):
            m = (np.abs(xx) < 0.25 * dur) & (n0 % 2 == par); m2 = (np.abs(xx) > 0.8 * dur) & (np.abs(xx) < 2.0 * dur) & (n0 % 2 == par)
            d.append((np.mean(f[m2]) - np.mean(f[m]), np.hypot(np.std(f[m]) / np.sqrt(max(m.sum(), 1)), np.std(f[m2]) / np.sqrt(max(m2.sum(), 1)))) if m.sum() >= 5 and m2.sum() >= 20 else (np.nan, np.nan))
        oe = float((d[0][0] - d[1][0]) / np.hypot(d[0][1], d[1][1])) if np.all(np.isfinite(d)) else None
        ph, dep, sg = RV.secondary_scan(t, f, per, t0, dur)
        row = {"snr": snr, "j": j, "kid": int(p["kid"]), "z": r["z"], "template": tm, "n_events": len(evs), "chi2r": chi2r, "sec_half": sec, "odd_even": oe, "scan_sigma": sg}
        row["spot_rule"] = bool(chi2r is not None and chi2r > float(TH["spot_scatter"]) ** 2)
        row["sec_half_rule"] = bool(sec is not None and sec > float(TH["secondary_sigma"]))
        row["odd_even_rule"] = bool(oe is not None and abs(oe) > float(TH["odd_even_sigma"]))
        row["scan_rule"] = bool(sg is not None and sg > 5.0)
        row["detected"] = bool(r["z"] >= float(TH["stat_threshold"]))
        row["survives"] = bool(row["detected"] and not (row["spot_rule"] or row["sec_half_rule"] or row["odd_even_rule"] or row["scan_rule"]))
        rows.append(row)
        print(row, flush=True)
(ROOT / "results" / "injection_vetting_survival.json").write_text(json.dumps(rows, indent=1, default=float))
for snr in (500.0, 1500.0, 3000.0):
    m = [r for r in rows if r["snr"] == snr]
    print(snr, "n", len(m), "detected", sum(r.get("detected", False) for r in m), "survive", sum(r.get("survives", False) for r in m), "spot", sum(r.get("spot_rule", False) for r in m))
