#!/usr/bin/env python3
"""patchsearch.py: look for an asteroid of one night in the images of another night, only where its allowed orbits put it (fast).

search() takes the orbits that onenight.py drew from those one night allows, carries them to the other night (nextnight.carry) and
gets a patch of sky, with one speed and bend for every place in it. Every calibrated single image is smoothed with the trail the
object must have (length and direction from its speed) and read on one sky grid along the motion. Each sky spot is compared with
itself in the other images of that night (median and scatter), so stars and defects that stay put cancel; no difference images, no
stacked images. Then the S/N is added along every track of the patch (4 sigma, all places, small changes of speed).
Controls: the same images and places with other speeds (backwards, half, double ...), which no real object of ours can have.
flux: brightness of the object on its own night (trackcheck's median_flux, same units); it says how strong it should be and in
which share of the patch it could not have been missed. Prints no sky positions: places are arcsec from the middle of the patch.
images(chip) as for trackcheck.run(). NEA_POSITIONS as for onenight.py.
Clouds are taken out with the stars in the patch (light: share of their light that arrives), and every image counts by its own depth
(its noise in calibrated flux), so a cloudy night and a field with only six images work too:
star=0.05 adds 5 % of the star light at a spot to its noise, for use when there are too few images to measure that spot's scatter."""
import json
import numpy as np
from scipy.ndimage import map_coordinates, median_filter
from scipy.signal import fftconvolve
import trackcheck as tc, twonights as tw, nextnight as nn

STEP = 0.6                                                            # arcsec, sky grid
OTHER = (-2.0, -1.5, -1.0, -0.7, -0.5, 0.4, 0.6, 1.4, 1.6, 2.0)       # wrong speeds, in units of the right one


def patch(samples, times, nmax=500):
    """Middle and shape of the patch, and how speed and bend follow from the place in it (coordinates along and across the motion)."""
    z = np.load(samples); P = z["p"][:: max(len(z["p"]) // nmax, 1)]; assert abs(float(z["T0"]) - tw.T0) < 1e-6, "wrong NEA_POSITIONS"
    t0 = 0.5 * (times[0] + times[-1]); t = np.linspace(times[0], times[-1], 9); h = (t - t0) * 24; span = abs(t0 - tw.TRK[0].t0) + 3
    X = nn.carry(P, *tw.observer(t), tw.ephem(tw.T0 - span, tw.T0 + span)); ra0, de0 = np.median(X[:, 0, 4]), np.median(X[:, 1, 4])
    x, y = tc.gnomonic(X[:, 0], X[:, 1], ra0, de0); B = np.linalg.pinv(np.column_stack([np.ones(9), h, h * h / 2, h ** 3 / 6])); cx, cy = x @ B.T, y @ B.T
    pa = np.arctan2(np.median(cx[:, 1]), np.median(cy[:, 1])); s, c = np.sin(pa), np.cos(pa); a, u = cx * s + cy * c, cx * c - cy * s
    M = np.column_stack([np.ones(len(P)), a[:, 0], u[:, 0]]); K = [np.linalg.lstsq(M, q[:, 1:], rcond=None)[0] for q in (a, u)]
    left = [float(np.std((q[:, 1:] - M @ k)[:, 0])) for q, k in zip((a, u), K)]; now = 5 * np.log10(X[:, 2, 4] * X[:, 3, 4])
    then = np.array([5 * np.log10(p[4] * np.linalg.norm(tw.state(p)[:3] - tw.NEAR[0](tw.T0))) for p in P])
    return dict(ra0=ra0, de0=de0, t0=t0, pa=pa, K=K, mu=np.array([a[:, 0].mean(), u[:, 0].mean()]), C=np.cov(a[:, 0], u[:, 0]) + np.eye(2) * 4, left=left, v=float(np.median(a[:, 1])), dmag=float(np.median(now - then)))


def kernel(img, Q, L, fwhm):
    """Trail template on this image's pixels, normalised so that the filtered image reads trackcheck's flux."""
    w = img["wcs"]; s, c = np.sin(Q["pa"]), np.cos(Q["pa"]); e = 5.0; ny, nx = img["data"].shape; r, d = w.all_pix2world(nx / 2, ny / 2, 0); r, d = float(r), float(d)
    p0 = np.array(w.all_world2pix(r, d, 0)); pa = (np.array(w.all_world2pix(*tc.inverse(e * s, e * c, r, d), 0)) - p0) / e; pc = (np.array(w.all_world2pix(*tc.inverse(e * c, -e * s, r, d), 0)) - p0) / e
    J = np.linalg.inv(np.column_stack([pa, pc])); R = int(np.ceil((L / 2 + 2 * fwhm) * np.hypot(*pa))) + 1; Y, X = np.mgrid[-R:R + 1, -R:R + 1]; A, U = J[0, 0] * X + J[0, 1] * Y, J[1, 0] * X + J[1, 1] * Y
    sg = fwhm / 2.3548; T = (tc.erf((A + L / 2) / (np.sqrt(2) * sg)) - tc.erf((A - L / 2) / (np.sqrt(2) * sg))) / 2 * np.exp(-U ** 2 / (2 * sg * sg)); return T


def smooth(img, Q, L, fwhm):
    """Trail-shaped flux at every pixel (zero point 30), NaN where less than 70 % of the trail lies on good pixels."""
    D = np.asarray(img["data"], float) * 10 ** (-0.4 * (img["zp"] - 30.0)); ok = np.isfinite(D); med = np.median(D[ok]); G = np.where(ok, D, med)
    n = 32; ny, nx = [k // n * n for k in G.shape]; low = np.median(G[:ny, :nx].reshape(ny // n, n, nx // n, n).swapaxes(1, 2).reshape(ny // n, nx // n, -1), axis=2); low = median_filter(low, 3)
    yy, xx = np.indices(G.shape); G = G - map_coordinates(low, [(yy.ravel() - (n - 1) / 2) / n, (xx.ravel() - (n - 1) / 2) / n], order=1, mode="nearest").reshape(G.shape); G[~ok] = 0
    T = kernel(img, Q, L, fwhm); T2 = T ** 2; f = fftconvolve(G, T[::-1, ::-1], mode="same"); g = fftconvolve(ok.astype(float), T2[::-1, ::-1], mode="same")
    return np.where(g > 0.7 * T2.sum(), f / np.maximum(g, 1e-9), np.nan)


def transparency(F, spread, least):
    """Share of the star light that arrives in every image: one factor per image and one brightness per star spot, fitted together, so that thin and thick clouds both count."""
    T = len(F); s0 = np.array([spread(f[np.isfinite(f)]) for f in F]); good = np.flatnonzero(np.isfinite(s0)); M = np.zeros(F.shape[1:]); n = M.copy(); light = np.ones(T)
    for k in good:
        ok = np.isfinite(F[k]); M += np.where(ok, F[k], 0) / s0[k]; n += ok
    spot = np.flatnonzero(((M > 12 * np.sqrt(np.maximum(n, 1))) & (n >= least)).ravel())
    if len(spot) < 100:
        return light
    Y = np.array([F[k].ravel()[spot] / s0[k] for k in good], float); ok = np.isfinite(Y); Y[~ok] = 0; q = np.ones(len(good)); W = ok.astype(float)
    for turn in range(30):
        S = (W * Y * q[:, None]).sum(0) / np.maximum((W * q[:, None] ** 2).sum(0), 1e-9); S = np.maximum(S, 0); w = W / (1 + (0.05 * q[:, None] * S) ** 2)      # bright stars: 5 % scatter from the seeing
        q = np.maximum((w * Y * S).sum(1) / np.maximum((w * S ** 2).sum(1), 1e-9), 1e-3); q /= np.percentile(q, 90)
        if turn > 5:
            W = ok * (abs(Y - q[:, None] * S) < 6 * np.sqrt(1 + (0.1 * q[:, None] * S) ** 2))
    light[good] = np.maximum(q * s0[good], 1e-9); return light / np.percentile(light[good], 95)


def grids(images, chips, times, Q, L, fwhm, half_a, half_c, log, least=10, star=0.02):
    """S/N of every image on the sky grid (image, along, across) that all tracks need at that moment, the noise behind it, and one noise value per image."""
    pa = Q["pa"]; s, c = np.sin(pa), np.cos(pa); h = (times - Q["t0"]) * 24; reach = abs(Q["v"]) * abs(h).max() + half_a
    A = np.arange(-reach, reach + STEP, STEP) + Q["mu"][0]; U = np.arange(-half_c, half_c + STEP, STEP) + Q["mu"][1]; F = np.full((len(times), len(A), len(U)), np.nan, np.float32)
    ka = np.r_[np.arange(0, len(A) - 1, 40), len(A) - 1]; ku = np.r_[np.arange(0, len(U) - 1, 40), len(U) - 1]; Ac, Uc = np.meshgrid(A[ka], U[ku], indexing="ij"); rc, dc = tc.inverse(Ac * s + Uc * c, Ac * c - Uc * s, Q["ra0"], Q["de0"])
    ia, iu = np.meshgrid(np.interp(np.arange(len(A)), ka, np.arange(len(ka))), np.interp(np.arange(len(U)), ku, np.arange(len(ku))), indexing="ij"); used = set()
    for chip in chips:
        for img in images(chip):
            k = int(np.argmin(abs(times - img["mjd"])))
            if abs(times[k] - img["mjd"]) > 1e-6:
                continue
            px, py = img["wcs"].all_world2pix(rc.ravel(), dc.ravel(), 0, quiet=True); ny, nx = img["data"].shape; near = (px > -200) & (px < nx + 200) & (py > -200) & (py < ny + 200)
            if not near.any():
                continue
            X = map_coordinates(px.reshape(rc.shape), [ia, iu], order=1); Y = map_coordinates(py.reshape(rc.shape), [ia, iu], order=1); on = (X > 5) & (X < nx - 6) & (Y > 5) & (Y < ny - 6)
            if on.sum() < 100:
                continue
            S = smooth(img, Q, L, fwhm); F[k][on] = map_coordinates(S, [Y[on], X[on]], order=1, cval=np.nan); used.add(str(chip))
    spread = lambda r: 1.4826 * np.median(abs(r - np.median(r))) if len(r) > 1000 else np.nan; blocks = [slice(i, i + 200) for i in range(0, len(A), 200)]; light = transparency(F, spread, least)
    F /= light[:, None, None]; G = np.array([spread(f[np.isfinite(f)]) for f in F])
    with np.errstate(all="ignore"):
        for turn in range(2):                                         # each sky spot against itself in the deeper images
            ref = np.flatnonzero(G <= max(2 * np.nanpercentile(G, 20), np.sort(G[np.isfinite(G)])[:max(least, 10)][-1])); B = np.concatenate([np.nanmedian(F[ref, b], 0) for b in blocks]); B[np.isfinite(F[ref]).sum(0) < least] = np.nan
            for k in range(len(times)):
                r = F[k] - B; G[k] = spread(r[np.isfinite(r)])
        own = np.concatenate([1.4826 * np.nanmedian(abs((F[ref, b] - B[b]) / G[ref, None, None]), 0) for b in blocks]); own = np.maximum(own, 1)
        for k in range(len(times)):
            N = np.sqrt((G[k] * own) ** 2 + (star * np.maximum(B, 0)) ** 2); Z = (F[k] - B) / N; F[k] = np.where(np.isfinite(Z), N, np.nan)
            if k == 0:
                Zs = np.empty_like(F)
            Zs[k] = Z
    return A, U, Zs, F, G, sorted(used), h, light


def sums(A, U, Z, N, h, Q, a, u, f=1.0, cap=6.0, flux=None, da=0.0, du=0.0, G=None, each=False):
    """Summed S/N of the tracks that start (at t0) at a, u; speed times f plus da, du (arcsec/h), images weighted by depth. With flux: the S/N the object should give."""
    W = np.where(np.isfinite(G), np.nanmin(G) / G, 0); w2 = np.zeros(len(a)); every = []
    M = np.column_stack([np.ones(len(a)), a, u]); va, vu = M @ Q["K"][0], M @ Q["K"][1]; S = np.zeros(len(a)); n = np.zeros(len(a), int); pos = n.copy(); E = S.copy()
    for k, x in enumerate(h):
        T = np.array([x, x * x / 2, x ** 3 / 6]); i = np.rint((a + f * (va @ T) + da * x - A[0]) / STEP).astype(int); j = np.rint((u + f * (vu @ T) + du * x - U[0]) / STEP).astype(int); ok = (i >= 0) & (i < len(A)) & (j >= 0) & (j < len(U))
        z = np.where(ok, Z[k][np.clip(i, 0, len(A) - 1), np.clip(j, 0, len(U) - 1)], np.nan); g = np.isfinite(z); S += W[k] * np.where(g, np.clip(np.nan_to_num(z), -3, cap), 0); w2 += W[k] ** 2 * g; n += g; pos += g & (np.nan_to_num(z) > 0); every.append(z)
        if flux is not None:
            E += W[k] * np.where(g, np.minimum(np.nan_to_num(flux / N[k][np.clip(i, 0, len(A) - 1), np.clip(j, 0, len(U) - 1)]), cap), 0)
    if each:
        return np.array(every)
    r = np.sqrt(np.maximum(w2, 1e-9)); return (S / r, n, pos) if flux is None else (S / r, n, pos, E / r)


def search(name, images, chips, times, samples, flux=None, exptime=120.0, fwhm=1.3, sigma=4.0, need=10, cap=6.0, every=1, log=print, least=10, star=0.02):
    times = np.sort(np.asarray(times))[::every]; Q = patch(samples, times); L = abs(Q["v"]) * exptime / 3600; w = np.sqrt(np.linalg.eigvalsh(Q["C"])); hh = abs((times - Q["t0"]) * 24).max()
    ra, ru = sigma * np.sqrt(Q["C"][0, 0]), sigma * np.sqrt(Q["C"][1, 1]); extra = 3 * max(Q["left"]) * hh + 3
    bend = max(abs(np.array([1, *Q["mu"]]) @ Q["K"][1]) @ np.array([hh, hh * hh / 2, hh ** 3 / 6]), 0) + sigma * np.hypot(*(np.sqrt(np.diag(Q["C"])) * abs(Q["K"][1][1:, 0]))) * hh
    speed = sigma * np.hypot(*(np.sqrt(np.diag(Q["C"])) * abs(Q["K"][0][1:, 0]))) * hh
    A, U, Z, N, M, used, h, light = grids(images, chips, times, Q, L, fwhm, 1.05 * ra + speed + extra, ru + bend + extra, log, least, star)
    a, u = np.meshgrid(np.arange(-ra, ra + 1.2, 1.2), np.arange(-ru, ru + 0.8, 0.8), indexing="ij"); a, u = a.ravel(), u.ravel(); d = np.column_stack([a, u]); keep = np.einsum("ij,jk,ik->i", d, np.linalg.inv(Q["C"]), d) < sigma ** 2; a, u = a[keep] + Q["mu"][0], u[keep] + Q["mu"][1]
    sa, su = 1.5 / hh, 0.8 / hh; na, nu = int(np.ceil(2.5 * Q["left"][0] / sa)), int(np.ceil(2.5 * Q["left"][1] / su)); drift = [(i * sa, j * su) for i in range(-na, na + 1) for j in range(-nu, nu + 1)]

    def best(f):
        top = None; full = np.full(len(a), -9.0)
        for da, du in drift:
            S, n, pos = sums(A, U, Z, N, h, Q, a, u, f, cap, None, da, du, M); S = np.where(n >= need, S, -9); i = int(np.argmax(S)); full = np.maximum(full, S)
            if top is None or S[i] > top[0]:
                top = (float(S[i]), i, int(n[i]), int(pos[i]), da, du)
        return top, full
    top, full = best(1.0); i = top[1]; off = np.array([a[i], u[i]]) - Q["mu"]; other = np.hypot(a - a[i], u - u[i]) > 15; ctr = [best(f)[0][0] for f in OTHER]
    S0, n0, _, *E = sums(A, U, Z, N, h, Q, a, u, 1.0, cap, None if flux is None else flux * 10 ** (-0.4 * Q["dmag"]) * tw.TRK[0].rate / abs(Q["v"]), 0.0, 0.0, M); W = np.exp(-0.5 * np.einsum("ij,jk,ik->i", np.column_stack([a, u]) - Q["mu"], np.linalg.inv(Q["C"]), np.column_stack([a, u]) - Q["mu"])); W /= W.sum()
    out = dict(name=name, images=len(times), chips=used, trail=round(L, 1), speed_arcsec_h=round(Q["v"], 1), patch_arcsec_1sigma=[round(float(v), 1) for v in w[::-1]], tracks=len(a) * len(drift), brightness_change_mag=round(Q["dmag"], 2), share_of_patch_covered=round(float(W[n0 >= need].sum()), 3),
               best=dict(sn=round(top[0], 2), images=top[2], positive=top[3], place=[round(float(v), 1) for v in off], sigma_from_middle=round(float(np.sqrt(off @ np.linalg.inv(Q["C"]) @ off)), 2), drift=[round(top[4], 2), round(top[5], 2)], each=[None if not np.isfinite(v) else round(float(v), 1) for v in sums(A, U, Z, N, h, Q, a[i:i + 1], u[i:i + 1], 1.0, cap, None, top[4], top[5], M, True)[:, 0]]),
               noise=[None if not np.isfinite(v) else round(float(v / np.nanmin(M)), 2) for v in M], light=[round(float(v), 3) for v in light],
               next_best_elsewhere=round(float(full[other].max()), 2) if other.any() else None, wrong_speeds=[round(v, 2) for v in ctr])
    if E:
        e = E[0]; limit = max(max(ctr) + 1.5, 7.0); out.update(expected_sn=round(float(np.median(e[n0 >= need])), 1) if (n0 >= need).any() else None, limit=round(limit, 1), share_where_it_could_not_be_missed=round(float(W[(n0 >= need) & (e > limit + 2)].sum()), 3))
    log(json.dumps(out)); return out, dict(Q=Q, a=a, u=u, S=full, A=A, U=U, Z=Z, h=h, top=top)
