#!/usr/bin/env python3
"""nextnight.py samples.npz corners.json out.json: could an asteroid seen on one night be in the images of the other nights?

samples.npz: orbits that onenight.py drew from those the one night allows. corners.json: list of
{"night": str, "mjd": mid-exposure UTC, "chip": str, "corners": [[ra, dec] x 4, in order around the chip]} for a few images a night.
Every orbit is carried to each image time (Sun, Earth, Moon, light time, turning Earth) and tested against every chip.
Prints shares and sizes only, no sky positions. NEA_POSITIONS as for onenight.py."""
import json, sys
import numpy as np
from scipy.integrate import solve_ivp
import trackcheck as tc, twonights as tw


def carry(P, tdb, ob, S):
    """RA, Dec, distance from Earth and from the Sun for orbits P at the given times."""
    lo, hi = min(tdb.min(), tw.T0) - 0.02, max(tdb.max(), tw.T0) + 0.02; out = []
    for p in P:
        y = tw.state(p); kw = dict(method="DOP853", rtol=1e-9, atol=1e-12, dense_output=True); g = lambda t, y: tw.acc(t, y, S)
        f = solve_ivp(g, (tw.T0, hi), y, **kw).sol; b = solve_ivp(g, (tw.T0, lo), y, **kw).sol; tau = 0.0
        for _ in range(4):
            t = tdb - tau; x = np.where(t >= tw.T0, f(np.maximum(t, tw.T0))[:3], b(np.minimum(t, tw.T0))[:3]).T; v = x - ob; r = np.linalg.norm(v, axis=1); tau = r / tw.CAUD
        out.append([np.degrees(np.arctan2(v[:, 1], v[:, 0])) % 360, np.degrees(np.arcsin(v[:, 2] / r)), r, np.linalg.norm(x - S[0](tdb), axis=1)])
    return np.array(out)                                              # orbit, quantity, time


def inside(ra, de, corners):
    c = np.asarray(corners, float); a0, d0 = c[0]
    x, y = tc.gnomonic(ra, de, a0, d0); cx, cy = tc.gnomonic(c[:, 0], c[:, 1], a0, d0); s = []
    for i in range(4):
        j = (i + 1) % 4; s.append((cx[j] - cx[i]) * (y - cy[i]) - (cy[j] - cy[i]) * (x - cx[i]))
    s = np.array(s); near = np.cos(np.radians(de - d0)) * np.cos(np.radians(ra - a0)) > 0.9
    return ((s > 0).all(0) | (s < 0).all(0)) & near


if __name__ == "__main__":
    z = np.load(sys.argv[1]); P = z["p"][:: max(len(z["p"]) // 500, 1)]; assert abs(float(z["T0"]) - tw.T0) < 1e-6, "wrong NEA_POSITIONS"
    J = json.load(open(sys.argv[2])); nights = sorted({q["night"] for q in J}); res = []
    allm = np.array(sorted({q["mjd"] for q in J})); span = max(abs(allm - tw.TRK[0].t0).max(), 1) + 3; S = tw.ephem(tw.T0 - span, tw.T0 + span)
    for night in nights:
        T = sorted({q["mjd"] for q in J if q["night"] == night}); t = np.array(T); X = carry(P, *tw.observer(t), S); on = np.zeros((len(P), len(t)), bool); chips = {}
        for q in J:
            if q["night"] == night:
                k = T.index(q["mjd"]); i = inside(X[:, 0, k], X[:, 1, k], q["corners"]); on[:, k] |= i; chips[q["chip"]] = chips.get(q["chip"], 0) + int(i.sum())
        m = len(t) // 2; x, y = tc.gnomonic(X[:, 0, m], X[:, 1, m], np.median(X[:, 0, m]), np.median(X[:, 1, m])); C = np.cov(np.array([x, y])) / 3600; w = np.sqrt(np.linalg.eigvalsh(C))
        c = np.array([u for q in J if q["night"] == night and q["mjd"] == T[m] for u in q["corners"]], float); fx, fy = tc.gnomonic(X[:, 0, m], X[:, 1, m], np.median(c[:, 0]), np.median(c[:, 1])); far = np.hypot(fx, fy) / 3600
        mag = 5 * np.log10(X[:, 2, m] * X[:, 3, m]); p0 = np.array([5 * np.log10(q[4] * np.linalg.norm(tw.state(q)[:3] - tw.NEAR[0](tw.T0))) for q in P]); hrs = (t[-1] - t[0]) * 24
        rx, ry = tc.gnomonic(X[:, 0, -1], X[:, 1, -1], X[:, 0, 0], X[:, 1, 0]) if hrs > 0.2 else (np.nan, np.nan); rate = np.hypot(rx, ry) / hrs if hrs > 0.2 else np.full(len(P), np.nan)
        s = sorted(chips.items(), key=lambda u: -u[1]); tot = on.size
        res.append(dict(night=night, days_from_seen=round(float(t[m] - tw.TRK[0].t0), 2), images_tested=len(t), orbits=len(P), share_on_a_chip=round(float(on.mean()), 3), share_ever_on_a_chip=round(float(on.any(1).mean()), 3),
                        spread_arcmin_1sigma=[round(float(v) / 60 * 60, 2) for v in w[::-1]], degrees_from_field_centre=[round(float(v), 2) for v in np.percentile(far, [2.5, 50, 97.5])],
                        rate_arcsec_h=[round(float(v), 1) for v in np.percentile(rate, [2.5, 50, 97.5])], brightness_change_mag=[round(float(v), 2) for v in np.percentile(mag - p0, [2.5, 50, 97.5])],
                        chips={k: round(v / tot, 3) for k, v in s[:6] if v}))
    json.dump(res, open(sys.argv[3], "w")); print(json.dumps(res))
