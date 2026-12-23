#!/usr/bin/env python3
"""positions.py out.csv STATED_ERROR night1.npz [night2.npz]: measure the reported positions again in the single images.

Every single image is used once, for the reported time nearest to it. The images of one time are lined up along the object's
path (the one orbit of twonights.link() for two nights, the night's own measured path for one) and searched together with the
trail template: where, along and across the motion, is the light? That offset from the path, added to the path at the reported
time, is the new position. Its error is where the squared S/N falls by c, the noise factor that the planted trails of the same
night gave (1 for ideal noise), times 1.5 along the motion (45 made-up positions scattered 1.22 times too much without it),
plus 0.10 arcsec for the star positions. Places with a total S/N below 5 are marked as not usable.
out.csv gets time, RA, Dec and errors: sky positions, so it stays on the server. Printed: offsets only, and chi-square of the
reported positions against their stated error (arcsec; one number, or one per position separated by commas).
NEA_POSITIONS as for twonights.py (for one night: its five rows written twice)."""
import csv, json, sys
import numpy as np
from astropy.time import Time
from scipy.stats import chi2
import trackcheck as tc, twonights as tw

GA, GC, SYS = np.arange(-6, 6.01, 0.1), np.arange(-1.6, 1.61, 0.05), 0.10


def refine(g, s2, drop):
    """Peak of a profile of squared S/N, and the half-width where it has fallen by drop."""
    k = int(np.clip(np.argmax(s2), 1, len(g) - 2)); q = s2[k - 1] - 2 * s2[k] + s2[k + 1]; x = g[k] + (0.5 * (s2[k - 1] - s2[k + 1]) / q * (g[1] - g[0]) if q < 0 else 0)
    f = np.linspace(g[0], g[-1], 6000); v = np.interp(f, g, s2) >= s2.max() - drop; lo, hi = f[(f <= g[k]) & ~v], f[(f >= g[k]) & ~v]    # nearest crossings on both sides
    return float(x), float(((hi[0] if len(hi) else g[-1]) - (lo[-1] if len(lo) else g[0])) / 2)


def run(z, err):
    T = tw.PT.mjd; two = len(z) == 2; rows, res = [], []
    if two:
        o, p, C, B = tw.link(z, log=None, full=False)
    for n in range(len(z)):
        r = json.loads(str(z[n]["out"])); F = tw.Fit(*[np.asarray(z[n][k], float) for k in ("Z", "w", "h")]); trk = tw.TRK[n]; t = trk.t0 + F.h / 24; q = np.array(r["path"]) - r["planted"]["bias"]
        line = (lambda m: tw.offsets(p, n, m, tw.observer(m))) if two else (lambda m: [v[0] for v in tw.path(q[None], (m - trk.t0) * 24)])
        al, ac = line(t); s, c = np.sin(trk.pa), np.cos(trk.pa); drop = max(1.0, r["planted"]["loss_median"] / chi2.median(8)); near = np.argmin(abs(t[:, None] - T[5 * n:5 * n + 5]), axis=1)
        for j in range(5 * n, 5 * n + 5):
            i = np.flatnonzero(near == j - 5 * n); G = tw.Fit(F.Z[i], F.w[i], F.h[i]); M = np.array([[G.total(al[i] + a, ac[i] + b) for b in GC] for a in GA]); S2 = np.clip(M, 0, None) ** 2
            (a, ea), (b, eb) = refine(GA, S2.max(1), 1.5 * drop), refine(GC, S2.max(0), drop); m = T[j:j + 1]; a0, b0 = [float(v[0]) for v in line(m)]; ra, rb = [float(v[0]) for v in tw.relative(tw.PRA[j:j + 1], tw.PDE[j:j + 1], m, n)]
            h = (T[j] - trk.t0) * 24; x = np.polyval(trk.px, h) + (a0 + a) * s + (b0 + b) * c; y = np.polyval(trk.py, h) + (a0 + a) * c - (b0 + b) * s; RA, DE = tc.inverse(x, y, trk.ra0, trk.dec0)
            v11, v22, v12 = (ea * s) ** 2 + (eb * c) ** 2 + SYS ** 2, (ea * c) ** 2 + (eb * s) ** 2 + SYS ** 2, (ea ** 2 - eb ** 2) * s * c; e = err[j % len(err)]
            rows.append([Time(T[j], format="mjd", scale="utc").isot + "Z", f"{float(RA):.7f}", f"{float(DE):.7f}", f"{np.sqrt(v11):.3f}", f"{np.sqrt(v22):.3f}", f"{v12 / np.sqrt(v11 * v22):.3f}"])
            res.append(dict(night=n + 1, position=j % 5 + 1, images=len(i), mean_time_minus_reported_min=round(float((t[i].mean() - T[j]) * 1440), 1), sn=round(float(M.max()), 1), usable=bool(M.max() >= 5), new=[round(a0 + a, 2), round(b0 + b, 2)], path=[round(a0, 2), round(b0, 2)], reported=[round(ra, 2), round(rb, 2)],
                            error=[round(ea, 2), round(eb, 2)], stated_error=e, reported_chi2=round(((ra - a0) ** 2 + (rb - b0) ** 2) / e ** 2, 1), new_chi2=round(a ** 2 / (ea ** 2 + SYS ** 2) + b ** 2 / (eb ** 2 + SYS ** 2), 1),
                            reported_minus_new_sigma=[round((ra - a0 - a) / np.hypot(ea, e), 1), round((rb - b0 - b) / np.hypot(eb, e), 1)]))
    k = 2 * len(res); a, b = sum(r["reported_chi2"] for r in res), sum(r["new_chi2"] for r in res); D = np.array([np.subtract(r["reported"], r["path"]) for r in res])
    return rows, dict(nights=len(z), offsets="arcsec along and across the motion, from the straight reference track", positions=res, reported_chi2=round(a, 1), reported_probability=float(f"{chi2.sf(a, k):.2g}"), new_chi2=round(b, 1), new_probability=float(f"{chi2.sf(b, k):.2g}"), numbers=k,
                      rms_reported_minus_path=np.round(np.sqrt((D ** 2).mean(0)), 2).tolist(), rms_error_new=np.round(np.sqrt((np.array([r["error"] for r in res]) ** 2).mean(0)), 2).tolist())


if __name__ == "__main__":
    rows, d = run([np.load(f, allow_pickle=True) for f in sys.argv[3:5]], [float(v) for v in sys.argv[2].split(",")])
    with open(sys.argv[1], "w", newline="") as f:
        w = csv.writer(f); w.writerow(["obsTime", "ra", "dec", "rmsRA", "rmsDec", "rmsCorr"]); w.writerows(rows)
    print(json.dumps(d))
