#!/usr/bin/env python3
"""jointplace.py: is the object at the one small place where an orbit fitted to its other nights puts it in a third field?

place() takes the orbit that manynights.py wrote (its JSON: p, covariance, T0; it stays on the server), draws orbits from it and
carries them to the images. They give a small ellipse (3 sigma, with 2 arcsec added to each error), one speed and its spread. Every
image is read with patchsearch5's trail filter, and the best track inside the ellipse is compared with the best track inside
ellipses of the same size, with the same speeds, at all other places of the field (reach arcsec around). The same images are then used
again with copies planted at other places, on orbits drawn in the same way and with the object's own brightness.
RULE fixed beforehand: S/N at least 6.0, positive in all images but at most one, and stronger than 99 % of the other places.
flux: brightness of the object in trackcheck's units (median_flux, zero point 30) on its own night. Its speed there (rate0, arcsec/h) and its
distances from Earth and Sun there (dist0, their product in au2) are taken from the reference track and the orbit, so that the trail here gets the right depth.
blind: second value of patchsearch5.search() for this field, if there is one: how far is its best place from the predicted one?
Returns the numbers and what sidefield.look() needs. Prints no sky positions."""
import json, os, tempfile
import numpy as np
from scipy.ndimage import maximum_filter, uniform_filter
import trackcheck as tc, twonights as tw, nextnight as nn, patchsearch5 as ps


def draws(orbit, n=400, seed=2):
    o = json.load(open(orbit)); assert abs(o["T0"] - tw.T0) < 1e-6, "wrong NEA_POSITIONS"
    return np.random.default_rng(seed).multivariate_normal(o["p"], np.array(o["C"]), n, method="cholesky")


def add(img, k, paths, fl, exptime, fwhm):
    """Image with trails added: paths = list of (RA, Dec, speed along RA and Dec directions in arcsec/h) at this image's time."""
    D = np.array(img["data"], np.float32); w = img["wcs"]; ny, nx = D.shape; sg = fwhm / 2.3548
    for (R0, D0, vx, vy), f in zip(paths, fl):
        px, py = (float(v) for v in w.all_world2pix(R0, D0, 0, quiet=True))
        if not (np.isfinite(px) and -60 < px < nx + 60 and -60 < py < ny + 60):
            continue
        r = np.hypot(vx, vy); sa, ca = vx / r, vy / r; q = [w.all_world2pix(*tc.inverse(5 * g, 5 * h, R0, D0), 0) for g, h in ((sa, ca), (ca, -sa))]
        J = np.linalg.inv(np.column_stack([(np.array(z, float) - [px, py]) / 5 for z in q])); l = r * exptime / 3600; m = int((l / 2 + 2.5 * fwhm) * 5) + 3; i0, j0 = int(round(py)), int(round(px))
        yy = np.arange(max(i0 - m, 0), min(i0 + m + 1, ny)); xx = np.arange(max(j0 - m, 0), min(j0 + m + 1, nx))
        if len(yy) and len(xx):
            gx, gy = np.meshgrid(xx - px, yy - py); A, U = J[0, 0] * gx + J[0, 1] * gy, J[1, 0] * gx + J[1, 1] * gy
            D[np.ix_(yy, xx)] += (f * 10 ** (0.4 * (img["zp"] - 30.0)) * (tc.erf((A + l / 2) / (np.sqrt(2) * sg)) - tc.erf((A - l / 2) / (np.sqrt(2) * sg))) / 2 * np.exp(-U ** 2 / (2 * sg * sg))).astype(np.float32)
    return dict(img, data=D)


def place(name, images, chips, times, orbit, flux, rate0=None, dist0=None, blind=None, need=5, cap=10.0, least=5, star=0.05, exptime=120.0, fwhm=1.3, reach=(300.0, 150.0), nplant=40, seed=11, log=print):
    p0 = np.array(json.load(open(orbit))["p"]); rate0 = rate0 or tw.TRK[0].rate; dist0 = dist0 or p0[4] * np.linalg.norm(tw.state(p0)[:3] - tw.NEAR[0](tw.T0))
    times = np.sort(np.asarray(times)); P = draws(orbit); f = tempfile.NamedTemporaryFile(suffix=".npz", dir=os.path.dirname(os.path.abspath(orbit)), delete=False); f.close(); np.savez(f.name, p=P, T0=tw.T0)
    try:
        Q = ps.patch(f.name, times, nmax=len(P))
    finally:
        os.remove(f.name)
    h = (times - Q["t0"]) * 24; hh = abs(h).max(); dt = 1 / 1440.0; T3 = np.sort(np.r_[times - dt, times + dt, times, Q["t0"]]); span = abs(Q["t0"] - tw.TRK[0].t0) + 3
    X = nn.carry(P, *tw.observer(T3), tw.ephem(tw.T0 - span, tw.T0 + span)); x, y = tc.gnomonic(X[:, 0], X[:, 1], Q["ra0"], Q["de0"]); s, c = np.sin(Q["pa"]), np.cos(Q["pa"]); al, ac = x * s + y * c, x * c - y * s
    k0 = int(np.argmin(abs(T3 - Q["t0"]))); H = (T3 - Q["t0"]) * 24; B = np.linalg.pinv(np.column_stack([H, H * H / 2, H ** 3 / 6]))      # speed, bend and its change of every drawn orbit from its own place
    Ka, Ku = (al - al[:, k0:k0 + 1]) @ B.T, (ac - ac[:, k0:k0 + 1]) @ B.T; Q["K"] = [np.vstack([K.mean(0), np.zeros((2, 3))]) for K in (Ka, Ku)]; Q["left"] = [float(K[:, 0].std()) for K in (Ka, Ku)]      # one speed for all places
    v = float(Ka[:, 0].mean()); Q["v"] = v; L = abs(v) * exptime / 3600; sa, su = 1.5 / hh, 0.8 / hh; na, nu = int(np.ceil(2.5 * Q["left"][0] / sa)), int(np.ceil(2.5 * Q["left"][1] / su)); drift = [(i * sa, j * su) for i in range(-na, na + 1) for j in range(-nu, nu + 1)]
    fl = flux * rate0 / abs(v) * dist0 ** 2 / float(np.median((X[:, 2, k0] * X[:, 3, k0]))) ** 2; Ci = np.linalg.inv(Q["C"]); sd = np.sqrt(np.diag(Q["C"])); half = [r + 3 * q + 2.5 * l * hh + 6 for r, q, l in zip(reach, sd, Q["left"])]
    half[1] += max(abs(Q["K"][1][0] @ np.array([hh, hh * hh / 2, hh ** 3 / 6])), abs(Q["K"][1][0] @ np.array([-hh, hh * hh / 2, -hh ** 3 / 6]))); half[0] += abs(Q["K"][0][0][1]) * hh * hh / 2 + abs(Q["K"][0][0][2]) * hh ** 3 / 6
    da, du = 1.2, 0.8; ga, gu = np.arange(-round(reach[0] / da), round(reach[0] / da) + 1) * da, np.arange(-round(reach[1] / du), round(reach[1] / du) + 1) * du; ga2, gu2 = np.meshgrid(ga, gu, indexing="ij")
    ea, eu = int(np.ceil(3 * sd[0] / da)), int(np.ceil(3 * sd[1] / du)); m1, m2 = np.meshgrid(np.arange(-ea, ea + 1) * da, np.arange(-eu, eu + 1) * du, indexing="ij"); foot = Ci[0, 0] * m1 ** 2 + 2 * Ci[0, 1] * m1 * m2 + Ci[1, 1] * m2 ** 2 <= 9.0
    d2 = Ci[0, 0] * ga2 ** 2 + 2 * Ci[0, 1] * ga2 * gu2 + Ci[1, 1] * gu2 ** 2; target = d2 <= 9.0; apart = ~maximum_filter(target, footprint=foot); a, u = ga2.ravel() + Q["mu"][0], gu2.ravel() + Q["mu"][1]

    def field(source, want=None):
        A, U, Z, N, M, used, hrs, light = ps.grids(source, chips, times, Q, L, fwhm, half[0], half[1], log, least, star); top = np.full(len(a), -9.0); which = np.zeros(len(a), int); seen = np.zeros(len(a), int)
        for j, (x1, x2) in enumerate(drift):
            S, n, pos = ps.sums(A, U, Z, N, hrs, Q, a, u, 1.0, cap, None, x1, x2, M); seen = np.maximum(seen, n); S = np.where((n >= need) & (pos >= n - 1) & (pos >= need), S, -9.0); b = S > top; top[b] = S[b]; which[b] = j
        return top.reshape(ga2.shape), which, seen.reshape(ga2.shape), (A, U, Z, N, M, used, hrs)
    top, which, seen, G = field(images); A, U, Z, N, M, used, hrs = G; best = maximum_filter(top, footprint=foot, mode="constant", cval=-9.0); full = uniform_filter((seen >= need).astype(float), size=(2 * ea + 1, 2 * eu + 1), mode="constant") > 0.8
    inner = (abs(ga2) <= reach[0] - 3 * sd[0]) & (abs(gu2) <= reach[1] - 3 * sd[1]); ctrl = best[apart & full & inner]; i = int(np.argmax(np.where(target, top, -99.0))); sn = float(top.ravel()[i]); x1, x2 = drift[which[i]]
    each = ps.sums(A, U, Z, N, hrs, Q, a[i:i + 1], u[i:i + 1], 1.0, cap, None, x1, x2, M, True)[:, 0]; E = ps.sums(A, U, Z, N, hrs, Q, a, u, 1.0, cap, fl, 0.0, 0.0, M)[3].reshape(ga2.shape); limit = float(np.percentile(ctrl, 99)) if len(ctrl) else np.inf
    area = float(foot.sum() * da * du); passed = lambda q: q >= 6.0 and q > limit
    out = dict(name=name, images=len(times), chips=used, trail=round(L, 1), speed_arcsec_h=round(v, 1), place_arcsec_1sigma=[round(float(q), 1) for q in sd], share_of_place_covered=round(float((seen[target] >= need).mean()), 3), steps_of_speed=len(drift),
               best=dict(sn=round(sn, 2), images=int(np.isfinite(each).sum()), positive=int((np.nan_to_num(each) > 0).sum()), from_predicted=[round(float(ga2.ravel()[i]), 1), round(float(gu2.ravel()[i]), 1)], sigma=round(float(np.sqrt(d2.ravel()[i])), 2), drift=[round(x1, 2), round(x2, 2)], each=[None if not np.isfinite(q) else round(float(q), 1) for q in each]),
               noise=[None if not np.isfinite(q) else round(float(q / np.nanmin(M)), 2) for q in M], other_places=dict(independent=int((apart & full & inner).sum() * da * du / area), median=round(float(np.median(ctrl)), 2), share_99=round(limit, 2), largest=round(float(ctrl.max()), 2), share_stronger=round(float((ctrl >= sn).mean()), 5)),
               expected_sn=round(float(np.median(E[target & (seen >= need)])), 1) if (target & (seen >= need)).any() else None, passes=bool(passed(sn)))
    if blind is not None:
        q = blind["Q"]; g = [blind["a"][blind["top"][1]], blind["u"][blind["top"][1]]]; s1, c1 = np.sin(q["pa"]), np.cos(q["pa"]); r1, d1 = tc.inverse(g[0] * s1 + g[1] * c1, g[0] * c1 - g[1] * s1, q["ra0"], q["de0"])
        x, y = tc.gnomonic(r1, d1, Q["ra0"], Q["de0"]); w = np.array([x * s + y * c, x * c - y * s]) - Q["mu"]; same = abs(q["t0"] - Q["t0"]) < 1e-6; out["blind_best_from_predicted"] = dict(arcsec=[round(float(z), 1) for z in w], sigma=round(float(np.sqrt(w @ Ci @ w)), 1), sn=round(float(blind["top"][0]), 2), same_middle_time=bool(same))
    if nplant:                                                       # copies at other places, on orbits drawn from the same fit, with the object's own brightness
        rng = np.random.default_rng(seed); ok = np.flatnonzero((apart & full & inner).ravel()); mid = [int(np.argmin(abs(T3 - t))) for t in times]; done = []
        for turn in range(4):
            C0 = []
            for j in rng.permutation(ok)[:20000]:
                if len(C0) + len(done) >= nplant:
                    break
                if all(Ci[0, 0] * (ga2.ravel()[j] - ga2.ravel()[z]) ** 2 + 2 * Ci[0, 1] * (ga2.ravel()[j] - ga2.ravel()[z]) * (gu2.ravel()[j] - gu2.ravel()[z]) + Ci[1, 1] * (gu2.ravel()[j] - gu2.ravel()[z]) ** 2 > 49 and np.hypot(ga2.ravel()[j] - ga2.ravel()[z], gu2.ravel()[j] - gu2.ravel()[z]) > 15 for z in C0):
                    C0.append(j)
            if not C0:
                break
            W = rng.integers(0, len(P), len(C0)); tr = {}
            for k, m in enumerate(mid):
                q = []
                for j, w in zip(C0, W):                               # path of drawn orbit w, moved from the predicted middle to place j
                    p1, p2 = al[w, m] + ga2.ravel()[j], ac[w, m] + gu2.ravel()[j]; d1 = (T3[m + 1] - T3[m - 1]) * 24; v1, v2 = (al[w, m + 1] - al[w, m - 1]) / d1, (ac[w, m + 1] - ac[w, m - 1]) / d1
                    q.append((*[float(z) for z in tc.inverse(p1 * s + p2 * c, p1 * c - p2 * s, Q["ra0"], Q["de0"])], v1 * s + v2 * c, v1 * c - v2 * s))
                tr[k] = q

            def planted(chip):
                for img in images(chip):
                    k = int(np.argmin(abs(times - img["mjd"])))
                    if abs(times[k] - img["mjd"]) < 1e-6:
                        yield add(img, k, tr[k], [fl] * len(C0), exptime, fwhm)
            b2 = maximum_filter(field(planted)[0], footprint=foot, mode="constant", cval=-9.0).ravel(); done += [float(b2[j]) for j in C0]
            if len(done) >= nplant:
                break
        out["planted"] = dict(copies=len(done), passed=int(sum(passed(q) for q in done)), median_sn=round(float(np.median(done)), 2), tenth_percentile=round(float(np.percentile(done, 10)), 2))
    log(json.dumps(out)); return out, dict(Q=Q, a=a, u=u, top=(sn, i, out["best"]["images"], out["best"]["positive"], x1, x2))
