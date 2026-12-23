#!/usr/bin/env python3
"""sidefield.py: second look at a place that patchsearch3.search() found in a field with only a few images, and its positions there.

look() reads the calibrated single images again with trackcheck's cutouts (not with patchsearch's filter): trail-shaped light at the
found place at the right moment, minus the median of the same sky spot in the images where the object is elsewhere. The noise of
every image is the scatter of the same quantity on empty tracks beside the found one (same images, same stars density, same
treatment, small shifts allowed for all). Then a trail template is fitted to each on-minus-off cutout: position and error.
A fit that ends at the edge of its box (6 arcsec along, 3 across) is no measurement: it is listed with used = false and left out of rows.
gap: how far (in fwhm, beyond the trail's length) the object must have moved before an image counts as "elsewhere"; three images taken within
a few minutes need a small one (0.9).
Images taken within a few minutes (minutes) then share one template, so that a weak object gives one good position per bunch instead of several bad ones.
rows go to a file that stays on the server, one per bunch or, with minutes=0, one per image (UTC, RA, Dec, error along, error across, position angle
of the motion, S/N); printed are no sky positions. flux of a bunch: brightness of the trail in the units of trackcheck's median_flux.
images(chip) as for trackcheck.run(). found = second value returned by patchsearch3.search()."""
import json
import numpy as np
from astropy.time import Time
from scipy.optimize import least_squares
import trackcheck as tc


def track(found):
    """Found track as a function of time (MJD UTC): RA, Dec; its speed (arcsec/h) and direction at the middle."""
    Q, i, da, du = found["Q"], found["top"][1], found["top"][4], found["top"][5]; a, u = found["a"][i], found["u"][i]; m = np.array([1, a, u]); va, vu = m @ Q["K"][0], m @ Q["K"][1]; s, c = np.sin(Q["pa"]), np.cos(Q["pa"])

    def at(mjd, dx=0.0, dy=0.0):
        h = (np.asarray(mjd) - Q["t0"]) * 24; T = np.array([h, h * h / 2, h ** 3 / 6]); al, ac = a + va @ T + da * h, u + vu @ T + du * h
        return tc.inverse(al * s + ac * c + dx, al * c - ac * s + dy, Q["ra0"], Q["de0"])
    return at, float(np.hypot(va[0] + da, vu[0] + du)), float(Q["pa"] + np.arctan2(vu[0] + du, va[0] + da))


def together(cut, times, at, pa, L, fwhm, minutes, scale):
    """One position per bunch of images taken within a few minutes: the same trail template, shifted in the same way from the found track, in all images of the bunch."""
    B, P, out = [], [], []
    for k in range(len(times)):
        if cut[k] is not None:
            B[-1].append(k) if B and (times[k] - times[B[-1][0]]) * 1440 <= minutes else B.append([k])
    near = (abs(tc.GA) <= 16) & (abs(tc.GC) <= 5); flank = abs(tc.GC) > 2.5; ga, gc = np.arange(-6, 6.01, 0.5), np.arange(-3, 3.01, 0.25)
    for b in B:
        J, V, E = [], [], []
        for k in b:
            im = cut[k]; ok = np.isfinite(im) & near; m = np.median(im[ok & flank]); e = 1.4826 * np.median(abs(im[ok & flank] - m)); J.append(ok); V.append((im - m)[ok] / e); E.append(e)
        v = np.concatenate(V); one = lambda x, y: np.concatenate([tc.weights(L, fwhm, x, y)[ok] / e for ok, e in zip(J, E)]); G = np.array([[(lambda w: w @ np.clip(v, -5, 10) / np.sqrt(w @ w))(one(x, y)) for y in gc] for x in ga]); i, j = np.unravel_index(int(G.argmax()), G.shape)
        n = np.cumsum([0] + [o.sum() for o in J]); back = np.zeros((len(v), len(b)))
        for i1 in range(len(b)):
            back[n[i1]:n[i1 + 1], i1] = 1.0
        q = least_squares(lambda q: q[2] * one(q[0], q[1]) + back @ q[3:] - v, [ga[i], gc[j], max(G[i, j] / np.sqrt((one(ga[i], gc[j]) ** 2).sum()), 1e-3), *[0.0] * len(b)], loss="soft_l1", f_scale=3.0, x_scale=[1, 0.3, max(np.mean(E), 1e-3), *[1.0] * len(b)], bounds=([-6.5, -3.3, 0, *[-np.inf] * len(b)], [6.5, 3.3, np.inf, *[np.inf] * len(b)]))
        C = np.linalg.inv(q.jac.T @ q.jac + 1e-12 * np.eye(3 + len(b))); ea, ec = scale * np.sqrt(C[0, 0]), scale * np.sqrt(C[1, 1]); used = bool(abs(q.x[0]) < 5.9 and abs(q.x[1]) < 2.9); t = float(np.mean(times[b])); s0, c0 = np.sin(pa), np.cos(pa); r0, d0 = at(t)
        ra, de = tc.inverse(q.x[0] * s0 + q.x[1] * c0, q.x[0] * c0 - q.x[1] * s0, r0, d0); out.append(dict(minute=round((t - times[0]) * 1440, 1), images=len(b), sn=round(float(G.max()), 1), flux=round(float(q.x[2]), 2), along=round(float(q.x[0]), 2), across=round(float(q.x[1]), 2), error=[round(float(ea), 2), round(float(ec), 2)], used=used))
        if used:
            P.append([Time(t, format="mjd", scale="utc").isot, float(ra), float(de), float(np.hypot(ea, 0.1)), float(np.hypot(ec, 0.1)), pa, float(G.max())])
    return P, out


def look(name, images, chips, times, found, rows, exptime=120.0, fwhm=1.3, ncontrol=300, seed=5, gap=4.0, minutes=12.0, scale=1.0, log=print):
    times = np.sort(np.asarray(times)); at, rate, pa = track(found); L = rate * exptime / 3600; bank = tc.Bank(L, fwhm); rng = np.random.default_rng(seed); tr = [at(times)]
    for _ in range(ncontrol):                                         # empty tracks beside it, moving in the same way
        r, g = rng.uniform(20, 150), rng.uniform(0, 2 * np.pi); tr.append(at(times, r * np.cos(g), r * np.sin(g)))
    res = tc.collect(images, chips, tr, bank, pa, times, need_cut=(0,)); nk = len(times); D = np.full((len(tr), nk, len(tc.DA), len(tc.DC)), np.nan); cut = [None] * nk
    for d in res.values():
        for k in range(nk):
            i = int(np.argmin(abs(d["t"] - times[k]))); off = rate * abs(d["t"] - times[k]) * 24 > L + gap * fwhm      # images in which the object is well away from this spot
            if abs(d["t"][i] - times[k]) > 1e-6 or off.sum() < 2:
                continue
            with np.errstate(all="ignore"):
                x = d["F"][i, :, k] - np.nanmedian(d["F"][off][:, :, k], 0); x[np.isfinite(d["F"][off][:, :, k]).sum(0) < 2] = np.nan
                new = np.isfinite(x) & ~np.isfinite(D[:, k]); D[:, k][new] = x[new]
                c0 = d["cut"][i, 0, k]; o = d["cut"][off, 0, k]
                if np.isfinite(c0).mean() > 0.7 and cut[k] is None:
                    cut[k] = c0 - np.nanmedian(o, 0)
    with np.errstate(all="ignore"):
        s = 1.4826 * np.nanmedian(abs(D[1:] - np.nanmedian(D[1:], (0, 2, 3), keepdims=True)), (0, 2, 3)); Z = np.clip(D / s[None, :, None, None], -5, 10)
    n = np.isfinite(Z).sum(1); S = np.where(n >= max(2, nk - 1 if nk > 3 else nk), np.nansum(Z, 1) / np.sqrt(np.maximum(n, 1)), np.nan); near = (abs(tc.DA)[:, None] <= 3) & (abs(tc.DC)[None, :] <= 1.0)
    T = np.array([np.nanmax(np.where(near, q, np.nan)) if np.isfinite(np.where(near, q, np.nan)).any() else np.nan for q in S]); empty = T[1:][np.isfinite(T[1:])]
    j = np.unravel_index(np.nanargmax(np.where(near, S[0], np.nan)), S[0].shape); z = Z[0][:, j[0], j[1]]; out, P = [], []
    sg = fwhm / 2.3548; model = lambda q: q[2] * tc.weights(L, fwhm, q[0], q[1]) + q[3]
    for k in range(nk):
        if cut[k] is None or not np.isfinite(z[k]):
            continue
        im = cut[k]; ok = np.isfinite(im) & (abs(tc.GA) <= 14) & (abs(tc.GC) <= 5); e = 1.4826 * np.median(abs(im[ok & (abs(tc.GC) > 2.5)] - np.median(im[ok & (abs(tc.GC) > 2.5)])))
        q = least_squares(lambda q: ((model(q) - im) / e)[ok], [tc.DA[j[0]], tc.DC[j[1]], max(np.nanmax(im[ok]) / 2, e), 0.0], loss="soft_l1", f_scale=3.0, bounds=([-6, -3, 0, -np.inf], [6, 3, np.inf, np.inf]))
        C = np.linalg.inv(q.jac.T @ q.jac + 1e-12 * np.eye(4)); ea, ec = np.sqrt(C[0, 0]), np.sqrt(C[1, 1])
        used = bool(abs(q.x[0]) < 5.9 and abs(q.x[1]) < 2.9); s0, c0 = np.sin(pa), np.cos(pa); r0, d0 = at(times[k]); ra, de = tc.inverse(q.x[0] * s0 + q.x[1] * c0, q.x[0] * c0 - q.x[1] * s0, r0, d0)
        out.append(dict(minute=round(float((times[k] - times[0]) * 1440), 1), sn=round(float(z[k]), 1), along=round(float(q.x[0]), 2), across=round(float(q.x[1]), 2), error=[round(float(ea), 2), round(float(ec), 2)], used=used))
        if used:
            P.append([Time(times[k], format="mjd", scale="utc").isot, float(ra), float(de), float(np.hypot(ea, 0.1)), float(np.hypot(ec, 0.1)), pa, float(z[k])])
    bunches = []
    if minutes:
        P, bunches = together([c if np.isfinite(v) else None for c, v in zip(cut, z)], times, at, pa, L, fwhm, minutes, scale)
    json.dump(P, open(rows, "w")); r = dict(name=name, images=nk, measured=int(np.isfinite(z).sum()), positive=int((z > 0).sum()), sn=round(float(T[0]), 2), rate_arcsec_h=round(rate, 1), trail=round(L, 1), empty_tracks=len(empty), empty_median=round(float(np.median(empty)), 2), empty_largest=round(float(empty.max()), 2), empty_above=int((empty >= T[0]).sum()), each=out, bunches=bunches)
    log(json.dumps(r)); return r
