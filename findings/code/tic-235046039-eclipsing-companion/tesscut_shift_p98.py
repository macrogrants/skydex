"""P98 diagnostic (added after seeing the 3x3 TESScut depths: about 4.9 ppt in sectors 31-33 (2020) against 7.5-7.9 ppt in sectors 87 and
98): is the 2020 depth low because the 2-sector ephemeris is off by some minutes in 2020, or is the dip shallower then? For each sector, the
3x3-pixel aperture light curve of the TESScut cube (vetlib.cutout, as in 33_centroid_sky.py), each point divided by the local median, then
the box depth (in-transit half-width 0.35 T14 as in 33_centroid_sky.py, and full-width T14) at time shifts of -60 to +60 min from the
predicted mid-transits (step 5 min, or the optional 8th argument). Also the mean epoch of the transits used.
Usage: tesscut_shift_p98.py <ra> <dec> <P> <T0> <T14_d> <sectors> <out.json> [step_min]"""
import sys, json, numpy as np
import vetlib as V
ra, dec, P, T0, T14 = (float(x) for x in sys.argv[1:6]); secs = [int(x) for x in sys.argv[6].split(",")]; out = dict(P=P, T0=T0, T14=T14, sectors=[])
for s in secs:
    o = dict(sector=s)
    try:
        c = V.cutout(ra, dec, s, size=11); t, cube, x0, y0 = c["t"], c["cube"], c["x0"], c["y0"]; xi, yi = int(round(x0)), int(round(y0))
        f = cube[:, yi - 1:yi + 2, xi - 1:xi + 2].sum(axis=(1, 2)); ok = np.isfinite(f) & np.isfinite(t); t, f = t[ok], f[ok]
        f = f / np.median(f) - 1; o["cadence_min"] = round(float(np.median(np.diff(t))) * 1440, 1); o["n"] = int(len(t))
        res = []
        step = int(sys.argv[8]) if len(sys.argv) > 8 else 5
        for sh in np.arange(-60, 61, step):
            tc = T0 + sh / 1440.; ep = np.round((t - tc) / P); dt = t - (tc + ep * P)
            r = dict(shift_min=int(sh))
            for name, hw in (("half", 0.35 * T14), ("full", 0.5 * T14)):
                i = np.abs(dt) < hw; b = (np.abs(dt) > 0.75 * T14) & (np.abs(dt) < 2.25 * T14)
                if i.sum() < 5: continue
                d = np.mean(f[b]) - np.mean(f[i]); e = np.hypot(np.std(f[i]) / np.sqrt(i.sum()), np.std(f[b]) / np.sqrt(b.sum()))
                r[name + "_ppt"] = round(1e3 * d, 2); r[name + "_err"] = round(1e3 * e, 2)
            res.append(r)
        o["scan"] = res; best = max(res, key=lambda r: r.get("half_ppt", -9)); o["best_shift_min"] = best["shift_min"]; o["depth_at_best_half_ppt"] = best.get("half_ppt"); o["depth_at_zero_half_ppt"] = [r for r in res if r["shift_min"] == 0][0].get("half_ppt")
        n_tr = len(np.unique(np.round((t - T0) / P)[np.abs(((t - T0 + 0.5 * P) % P) - 0.5 * P) < 0.35 * T14])); o["n_transits"] = int(n_tr); o["mean_epoch"] = round(float(np.mean(np.round((t - T0) / P))), 1)
    except Exception as ex: o["error"] = repr(ex)[:150]
    out["sectors"].append(o); print(json.dumps({k: v for k, v in o.items() if k != "scan"}), flush=True)
json.dump(out, open(sys.argv[7], "w"), indent=1)
