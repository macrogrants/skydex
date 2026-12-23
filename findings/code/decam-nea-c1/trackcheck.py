#!/usr/bin/env python3
"""trackcheck.py: does a moving object really follow a given track through one night of images?

Independent of the search pipeline on purpose: it reads the calibrated single images only.
No difference images, no templates, no stacks, no block centroids, no summed S/N as the deciding number.

Idea. The object should be at sky spot P_k when image k is taken. A trail-shaped flux is measured
  - at P_k in image k               ("on"), and
  - at the same P_k in every other image of that chip ("off": the object is somewhere else then).
A star, a galaxy or a chip defect is there in "off" as well, so it cancels. Only light that is present
exactly when the object should be there makes "on" stand out.

Deciding numbers: rank of "on" among "off" (no noise model), share of positive images, re-ordering test,
result on images that were not used to fine-tune the track, empty control tracks treated in the same way,
and the length, width and angle of the trail.

The caller supplies images(chip): a function that yields dicts
   id (str), data (2-D float array, NaN = bad), wcs (astropy WCS), mjd (UTC, MIDDLE of exposure), exptime (s), zp (mag)
"""
import json
import warnings
import numpy as np
from scipy.ndimage import map_coordinates
from scipy.optimize import least_squares
from scipy.special import erf

warnings.simplefilter("ignore", RuntimeWarning)          # all-NaN slices at chip edges are expected
ARC = 206264.80624709636
STEP = 0.5
AL = np.arange(-20, 20.01, STEP)      # arcsec along the motion
AC = np.arange(-8, 8.01, STEP)        # arcsec across it
GA, GC = np.meshgrid(AL, AC, indexing="ij")
DA = np.arange(-8, 8.01, 1.0)         # fine-tuning offsets along
DC = np.arange(-2, 2.01, 0.5)         # and across


# ---------- geometry ----------
def gnomonic(ra, dec, ra0, dec0):
    a, d, a0, d0 = map(np.radians, (ra, dec, ra0, dec0))
    c = np.sin(d0) * np.sin(d) + np.cos(d0) * np.cos(d) * np.cos(a - a0)
    return (np.cos(d) * np.sin(a - a0) / c * ARC,
            (np.cos(d0) * np.sin(d) - np.sin(d0) * np.cos(d) * np.cos(a - a0)) / c * ARC)


def inverse(x, y, ra0, dec0):
    x, y = np.asarray(x) / ARC, np.asarray(y) / ARC
    a0, d0 = np.radians(ra0), np.radians(dec0)
    den = np.cos(d0) - y * np.sin(d0)
    ra = a0 + np.arctan2(x, den)
    dec = np.arctan2(np.sin(d0) + y * np.cos(d0), np.hypot(x, den))
    return np.degrees(ra) % 360, np.degrees(dec)


class Track:
    """Straight, constant-speed track through measured positions (deg), times in MJD UTC."""

    def __init__(self, mjd, ra, dec):
        mjd, ra, dec = map(np.asarray, (mjd, ra, dec))
        self.ra0, self.dec0, self.t0 = ra.mean(), dec.mean(), mjd.mean()
        x, y = gnomonic(ra, dec, self.ra0, self.dec0)
        h = (mjd - self.t0) * 24
        self.px, self.py = np.polyfit(h, x, 1), np.polyfit(h, y, 1)
        self.rate = np.hypot(self.px[0], self.py[0])                  # arcsec/h
        self.pa = np.arctan2(self.px[0], self.py[0])                  # east of north, rad

    def at(self, mjd, dx=0.0, dy=0.0):
        h = (np.asarray(mjd) - self.t0) * 24
        return inverse(np.polyval(self.px, h) + dx, np.polyval(self.py, h) + dy, self.ra0, self.dec0)


# ---------- measuring ----------
def weights(L, fwhm, da=0.0, dc=0.0):
    s = fwhm / 2.3548
    a = GA - da
    return (erf((a + L / 2) / (np.sqrt(2) * s)) - erf((a - L / 2) / (np.sqrt(2) * s))) / 2 * np.exp(-(GC - dc) ** 2 / (2 * s * s))


def cutouts(img, ra, dec, pa):
    """(n, nal, nac) cutouts, rows along the motion. NaN outside the chip or on bad pixels."""
    ra, dec = np.atleast_1d(ra), np.atleast_1d(dec)
    sa, ca, e = np.sin(pa), np.cos(pa), 5.0
    r1, d1 = zip(*[inverse(e * sa, e * ca, r, d) for r, d in zip(ra, dec)])
    r2, d2 = zip(*[inverse(e * ca, -e * sa, r, d) for r, d in zip(ra, dec)])
    px, py = img["wcs"].all_world2pix(np.r_[ra, r1, r2], np.r_[dec, d1, d2], 0, quiet=True)
    n = len(ra)
    x0, y0 = px[:n], py[:n]
    ax, ay = (px[n:2 * n] - x0) / e, (py[n:2 * n] - y0) / e
    bx, by = (px[2 * n:] - x0) / e, (py[2 * n:] - y0) / e
    X = x0[:, None, None] + GA * ax[:, None, None] + GC * bx[:, None, None]
    Y = y0[:, None, None] + GA * ay[:, None, None] + GC * by[:, None, None]
    out = map_coordinates(img["data"], [Y.ravel(), X.ravel()], order=1, cval=np.nan, prefilter=False)
    out = out.reshape(X.shape).astype(np.float32)
    flank = np.abs(AC) >= 3.5
    with np.errstate(all="ignore"):
        b = np.nanmedian(out[:, :, flank].reshape(n, -1), axis=1)
    return (out - b[:, None, None]) * 10 ** (-0.4 * (img["zp"] - 30.0))


class Bank:
    """Trail-shaped flux at every fine-tuning offset, from cutouts."""

    def __init__(self, L, fwhm):
        self.W = np.array([weights(L, fwhm, a, c).ravel() for a in DA for c in DC], np.float32)
        self.L, self.fwhm = L, fwhm

    def flux(self, C):
        F = C.reshape(len(C), -1)
        ok = np.isfinite(F)
        num = np.where(ok, F, 0) @ self.W.T
        den = ok.astype(np.float32) @ (self.W ** 2).T
        full = (self.W ** 2).sum(1)
        f = np.where(den > 0.7 * full, num / np.maximum(den, 1e-9), np.nan)       # needs 70% of the trail on good pixels
        return f.reshape(len(C), len(DA), len(DC))


def collect(images, chips, tracks, bank, pa, times, need_cut=(0,)):
    """tracks: list of (ra[k], dec[k]) for the image times. Returns per chip flux[i, track, k, da, dc]."""
    res = {}
    nk = len(times)
    for chip in chips:
        F, cuts, ids, tt = [], [], [], []
        for img in images(chip):
            f = np.full((len(tracks), nk, len(DA), len(DC)), np.nan, np.float32)
            cc = np.full((len(need_cut), nk, len(AL), len(AC)), np.nan, np.float32)
            for j, (ra, dec) in enumerate(tracks):
                px, py = img["wcs"].all_world2pix(ra, dec, 0, quiet=True)
                ny, nx = img["data"].shape
                on = np.where((px > 5) & (px < nx - 6) & (py > 5) & (py < ny - 6))[0]
                if len(on) == 0:
                    continue
                C = cutouts(img, ra[on], dec[on], pa)
                f[j, on] = bank.flux(C)
                if j in need_cut:
                    cc[need_cut.index(j), on] = C
            F.append(f); cuts.append(cc); ids.append(img["id"]); tt.append(img["mjd"])
        if F:
            res[chip] = dict(F=np.array(F), cut=np.array(cuts), ids=ids, t=np.array(tt))
    return res


def excess(res, times, j, plant=None, bank=None):
    """on - off for track j. Returns dict with s[k,da,dc], rank[k,da,dc], chip of each k, on/off arrays."""
    nk = len(times)
    s = np.full((nk, len(DA), len(DC)), np.nan); r = s.copy(); chipof = np.array([None] * nk, object)
    store = {}
    gap = np.median(np.diff(np.sort(times)))
    for chip, d in res.items():
        F = d["F"][:, j]                                              # image, k, da, dc
        for k in range(nk):
            i = np.argmin(abs(d["t"] - times[k]))
            if abs(d["t"][i] - times[k]) > 1e-6 or not np.isfinite(F[i, k]).any():
                continue
            on = F[i, k].copy()
            if plant is not None:
                on = on + plant[k]
            offmask = abs(d["t"] - times[k]) > 1.5 * gap              # object is well away from P_k then
            off = F[offmask, k]
            n = np.isfinite(off).sum(0)
            with np.errstate(all="ignore"):
                b = np.nanmedian(off, 0); m = 1.4826 * np.nanmedian(abs(off - b), 0)
                sk = (on - b) / m; rk = np.where(np.isfinite(on), (off < on).sum(0) / np.maximum(n, 1), np.nan)
            good = (n >= 15) & np.isfinite(sk)
            if good.sum() < good.size / 2:
                continue
            s[k] = np.where(good, sk, np.nan); r[k] = np.where(good, rk, np.nan); chipof[k] = chip
            store[k] = (on, off, b, m)
    return dict(s=s, rank=r, chip=chipof, store=store)


# ---------- fine-tuning on one half, judging on the other ----------
def combos():
    return np.array([(a, c, ra, rc) for a in np.arange(-6, 6.1, 1) for c in np.arange(-1.5, 1.6, 0.5)
                     for ra in (-2, -1, 0, 1, 2) for rc in (-1, -0.5, 0, 0.5, 1)])


CB = combos()


def pick(arr, h, cb):
    """arr[k,da,dc] -> value for every k at offset a+ra*h, c+rc*h (nearest grid point)."""
    ia = np.clip(np.rint((cb[..., 0:1] + cb[..., 2:3] * h - DA[0]) / (DA[1] - DA[0])).astype(int), 0, len(DA) - 1)
    ic = np.clip(np.rint((cb[..., 1:2] + cb[..., 3:4] * h - DC[0]) / (DC[1] - DC[0])).astype(int), 0, len(DC) - 1)
    return arr[np.arange(len(h)), ia, ic]


def halves(ex, times):
    """Track fine-tuned on every other image, judged on the images in between, and the reverse."""
    h = (times - times.mean()) * 24
    use = np.where([c is not None for c in ex["chip"]])[0]
    sets = (use[0::2], use[1::2])
    out_s, out_r = np.full(len(times), np.nan), np.full(len(times), np.nan)
    best = []
    V = pick(ex["s"], h, CB)                                          # combo, k
    for tune, judge in (sets, sets[::-1]):
        score = np.nansum(np.clip(V[:, tune], -3, 6), 1)
        cb = CB[np.argmax(score)]
        best.append(cb)
        out_s[judge] = pick(ex["s"], h, cb[None])[0][judge]
        out_r[judge] = pick(ex["rank"], h, cb[None])[0][judge]
    return out_s, out_r, best


def summary(s, r, chip):
    k = np.isfinite(s)
    d = dict(images=int(k.sum()), positive=int((s[k] > 0).sum()), median_sn=float(np.median(s[k])) if k.any() else None,
             top10=int((r[k] > 0.9).sum()), mean_rank=float(np.mean(r[k])) if k.any() else None)
    d["by_chip"] = {c: dict(images=int((k & (chip == c)).sum()), positive=int((s[k & (chip == c)] > 0).sum()),
                            top10=int((r[k & (chip == c)] > 0.9).sum()), median_sn=round(float(np.median(s[k & (chip == c)])), 2))
                    for c in sorted({c for c in chip[k]})}
    return d


def reorder_test(ex, times, best, n=100000, seed=3):
    """Median rank of 'on' against the same statistic after re-ordering the images."""
    h = (times - times.mean()) * 24
    cb = np.mean(best, 0)
    rng = np.random.default_rng(seed)
    ks = sorted(ex["store"])
    ia = lambda k: int(np.clip(round((cb[0] + cb[2] * h[k] - DA[0]) / (DA[1] - DA[0])), 0, len(DA) - 1))
    ic = lambda k: int(np.clip(round((cb[1] + cb[3] * h[k] - DC[0]) / (DC[1] - DC[0])), 0, len(DC) - 1))
    real, null = [], []
    for k in ks:
        on, off, b, m = ex["store"][k]
        a, c = ia(k), ic(k)
        o = off[:, a, c]; o = o[np.isfinite(o)]
        if not np.isfinite(on[a, c]) or len(o) < 15:
            continue
        real.append((on[a, c] - b[a, c]) / m[a, c])
        null.append(((o - b[a, c]) / m[a, c])[rng.integers(0, len(o), n)])
    real, null = np.array(real), np.median(np.array(null), 0)
    return dict(median_real=float(np.median(real)), largest_median_reordered=float(null.max()), reorderings=n,
                as_large=int((null >= np.median(real)).sum()))


def shape(res, times, best, rate_L, fwhm, nboot=200, seed=5):
    """Average image of the trail (own-spot sky removed) and its fitted length, width and angle."""
    h = (times - times.mean()) * 24
    cb = np.mean(best, 0)
    gap = np.median(np.diff(np.sort(times)))
    D = []
    for chip, d in res.items():
        C = d["cut"][:, 0]
        for k in range(len(times)):
            i = np.argmin(abs(d["t"] - times[k]))
            if abs(d["t"][i] - times[k]) > 1e-6 or np.isfinite(C[i, k]).mean() < 0.8:
                continue
            off = C[abs(d["t"] - times[k]) > 1.5 * gap, k]
            if np.isfinite(off).all((1, 2)).sum() < 15:
                continue
            with np.errstate(all="ignore"):
                m = np.nanmedian(off, 0); n = 1.4826 * np.nanmedian(abs(off - m), 0)
            z = (C[i, k] - m) / np.nanmedian(n)
            z = np.where(n > 3 * np.nanmedian(n), np.nan, np.clip(z, -5, 5))          # drop spots under bright stars
            sa, sc = int(round((cb[0] + cb[2] * h[k]) / STEP)), int(round((cb[1] + cb[3] * h[k]) / STEP))
            D.append(np.roll(np.roll(z, -sa, 0), -sc, 1))
    D = np.array(D)
    if len(D) < 10:
        return None

    def model(p):
        a0, c0, L, w, th, A, b = p
        a = (GA - a0) * np.cos(th) + (GC - c0) * np.sin(th); c = -(GA - a0) * np.sin(th) + (GC - c0) * np.cos(th)
        s = abs(w) / 2.3548 + 1e-3
        return A * (erf((a + L / 2) / (np.sqrt(2) * s)) - erf((a - L / 2) / (np.sqrt(2) * s))) / 2 * np.exp(-c * c / (2 * s * s)) + b

    def fit(im):
        ok = np.isfinite(im) & (abs(GA) <= 16) & (abs(GC) <= 6)
        best_ = None
        for L0 in (4.0, 8.0, 12.0):
            q = least_squares(lambda p: (model(p) - im)[ok], [0, 0, L0, fwhm, 0, max(np.nanmax(im) / 2, 0.05), 0],
                              bounds=([-6, -2, 0.5, 0.5, -1.2, 0, -1], [6, 2, 30, 5, 1.2, 20, 1]))
            if best_ is None or q.cost < best_.cost:
                best_ = q
        return best_.x
    im = np.nanmean(D, 0)
    p = fit(im)
    rng = np.random.default_rng(seed)
    P = np.array([fit(np.nanmean(D[rng.integers(0, len(D), len(D))], 0)) for _ in range(nboot)])
    e = 1.4826 * np.median(abs(P - np.median(P, 0)), 0)
    noise = 1.0 / np.sqrt(len(D))
    al = [round(float(np.nanmean(im[(abs(GA - a) < 0.6) & (abs(GC - p[1]) <= 0.75)]) / noise), 1) for a in np.arange(-18, 18.1, 1.5)]
    ac = [round(float(np.nanmean(im[(abs(GA - p[0]) < max(p[2] / 2 - 1, 1)) & (abs(GC - c) < 0.3)]) / noise), 1) for c in np.arange(-6, 6.1, 0.5)]
    return dict(images=len(D), expected_length=round(rate_L, 1), length=[round(p[2], 1), round(e[2], 1)], width_fwhm=[round(p[3], 2), round(e[3], 2)],
                angle_deg=[round(np.degrees(p[4]), 1), round(np.degrees(e[4]), 1)], centre_along=[round(p[0], 1), round(e[0], 1)],
                centre_across=[round(p[1], 2), round(e[1], 2)], profile_along_from_m18_step1p5=al, profile_across_from_m6_step0p5=ac)


def run(name, images, chips, track, times, exptime=120.0, fwhm=1.2, ncontrol=200, seed=11, minuse=0.7, log=print):
    """Full check of one track in one night. times: mid-exposure MJD (UTC) of all images of the night."""
    times = np.sort(np.asarray(times))
    L = track.rate * exptime / 3600
    bank = Bank(L, fwhm)
    rng = np.random.default_rng(seed)
    tr = [track.at(times)]
    shifts = []
    for _ in range(ncontrol):
        rad, ang = rng.uniform(25, 250), rng.uniform(0, 2 * np.pi)
        shifts.append((rad * np.cos(ang), rad * np.sin(ang))); tr.append(track.at(times, *shifts[-1]))
    res = collect(images, chips, tr, bank, track.pa, times)
    main = excess(res, times, 0)
    s, r, best = halves(main, times)
    out = dict(name=name, rate_arcsec_h=round(track.rate, 1), pa_deg=round(np.degrees(track.pa), 1), trail_length=round(L, 1),
               track=summary(s, r, main["chip"]), offsets_found=[list(map(float, b)) for b in best],
               reorder=reorder_test(main, times, best), shape=shape(res, times, best, L, fwhm))
    nuse = out["track"]["images"]
    # flux of the object in cutout units, used for planting
    h = (times - times.mean()) * 24
    fl = [main["store"][k][0] - main["store"][k][2] for k in sorted(main["store"])]
    kk = sorted(main["store"])
    cb = np.mean(best, 0)
    onflux = [pick(np.array(fl), h[kk], cb[None])[0]]
    amp = float(np.nanmedian(onflux))
    out["median_flux"] = amp
    empty, planted = [], []
    for j in range(1, len(tr)):
        ex = excess(res, times, j)
        if sum(c is not None for c in ex["chip"]) < minuse * nuse:
            continue
        s_, r_, _ = halves(ex, times)
        empty.append(summary(s_, r_, ex["chip"]))
        a0, c0, ra, rc = rng.uniform(-4, 4), rng.uniform(-1, 1), rng.uniform(-1.5, 1.5), rng.uniform(-0.7, 0.7)
        pl = np.zeros((len(times), len(DA), len(DC)), np.float32)
        for k in range(len(times)):
            unit = weights(L, fwhm, a0 + ra * h[k], c0 + rc * h[k]).ravel().astype(np.float32)
            pl[k] = amp * (bank.W @ unit / (bank.W ** 2).sum(1)).reshape(len(DA), len(DC))
        ep = excess(res, times, j, plant=pl)
        s_, r_, _ = halves(ep, times)
        planted.append(summary(s_, r_, ep["chip"]))
    f10 = lambda q: q["top10"] / max(q["images"], 1)
    fp = lambda q: q["positive"] / max(q["images"], 1)
    stat = lambda L_, g: dict(n=len(L_), median=round(float(np.median([g(q) for q in L_])), 2), largest=round(float(np.max([g(q) for q in L_])), 2),
                              smallest=round(float(np.min([g(q) for q in L_])), 2)) if L_ else None
    out["empty_tracks"] = dict(share_top10=stat(empty, f10), share_positive=stat(empty, fp), median_sn=stat(empty, lambda q: q["median_sn"]))
    out["planted_tracks"] = dict(share_top10=stat(planted, f10), share_positive=stat(planted, fp), median_sn=stat(planted, lambda q: q["median_sn"]))
    # rules, fixed before any real image was read
    T, S, R = out["track"], out["shape"], out["reorder"]
    rule = {
        "a_top10_share_at_least_0.40": f10(T) >= 0.40,
        "b_each_chip_with_10_images_top10_at_least_0.30": all(v["top10"] / v["images"] >= 0.30 for v in T["by_chip"].values() if v["images"] >= 10),
        "c_no_reordering_as_large": R["as_large"] == 0,
        "d_no_empty_track_above_0.35": out["empty_tracks"]["share_top10"] is not None and out["empty_tracks"]["share_top10"]["largest"] <= 0.35,
        "e_trail_length_within_25pc_or_3sigma": S is not None and abs(S["length"][0] - L) <= max(0.25 * L, 3 * S["length"][1]) and abs(S["length"][0] - L) <= 0.5 * L,
        "f_trail_angle_within_15deg_or_3sigma": S is not None and abs(S["angle_deg"][0]) <= max(15, 3 * S["angle_deg"][1]) and abs(S["angle_deg"][0]) <= 30,
        "g_trail_width_below_2p5_arcsec": S is not None and S["width_fwhm"][0] <= 2.5,
        "h_valid_at_least_80pc_planted_pass_a": len(planted) > 0 and np.mean([f10(q) >= 0.40 for q in planted]) >= 0.8,
    }
    out["rules"] = {k: bool(v) for k, v in rule.items()}
    out["passes"] = bool(all(rule.values()))
    log(json.dumps(out, indent=1))
    return out
