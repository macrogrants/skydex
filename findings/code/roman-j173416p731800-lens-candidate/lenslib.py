"""Stage B library: elliptical-median galaxy model, residual segments, machine grades, lens injection.
Rules: work/lens/RULES_2026-12-11.md (and its amendments)."""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import numpy as np
from scipy import ndimage

PIX = 0.055
NJY = 71.05
HS = 80
S = 2 * HS + 1
YY, XX = np.mgrid[0:S, 0:S].astype(np.float64)
RMIN, RMAX = 0.4 / PIX, 4.0 / PIX
PSF_RMS = 2.1     # px: rms width of a point source in the smoothed detection map (PSF sigma 1.45 px and 1.5 px smoothing)
SEED, GROW = 3.0, 1.5   # hysteresis thresholds of the detection map
# BLUE thresholds (mag) by blue filter, colour = blue - F158
BLUE_THR = {"f062": -0.30, "f087": -0.30, "f106": -0.15, "f129": -0.10}
RED_CUT = {"f062": 1.8, "f087": 1.2, "f106": 0.45, "f129": 0.20}   # f087 value is not used by the declared rules (kept for completeness)


def geometry(img):
    """centroid, axis ratio, PA (rad, of the major axis, from +x towards +y) from the detection-filter cutout."""
    c = HS
    s = np.clip(np.nan_to_num(img[c - 3:c + 4, c - 3:c + 4]), 0, None)
    yy, xx = np.mgrid[-3:4, -3:4]
    t = s.sum()
    xc, yc = (c + (s * xx).sum() / t, c + (s * yy).sum() / t) if t > 0 else (c, c)
    dx, dy = XX - xc, YY - yc
    m = (dx * dx + dy * dy) <= (0.8 / PIX) ** 2
    w = np.clip(np.nan_to_num(img), 0, None) * m
    t = w.sum()
    if t <= 0:
        return xc, yc, 1.0, 0.0
    sxx, syy, sxy = (w * dx * dx).sum() / t, (w * dy * dy).sum() / t, (w * dx * dy).sum() / t
    tr, det = sxx + syy, sxx * syy - sxy * sxy
    d = np.sqrt(max(tr * tr / 4 - det, 0))
    l1, l2 = tr / 2 + d, max(tr / 2 - d, 1e-6)
    q = float(np.clip(np.sqrt(l2 / l1), 0.3, 1.0))
    pa = 0.5 * np.arctan2(2 * sxy, sxx - syy)
    return xc, yc, q, pa


class Geom:
    def __init__(self, xc, yc, q, pa):
        self.xc, self.yc, self.q, self.pa = xc, yc, q, pa
        dx, dy = XX - xc, YY - yc
        self.dx, self.dy = dx, dy
        self.r = np.hypot(dx, dy)
        self.th = np.degrees(np.arctan2(dy, dx))
        xp = dx * np.cos(pa) + dy * np.sin(pa); yp = -dx * np.sin(pa) + dy * np.cos(pa)
        self.re = np.sqrt(xp * xp + (yp / q) ** 2)
        e = [0.0, 0.5]
        while e[-1] < self.re.max() + 1:
            e.append(max(e[-1] + 1.0, e[-1] * 1.12))
        self.edges = np.array(e)
        self.bin = np.clip(np.digitize(self.re.ravel(), self.edges) - 1, 0, len(e) - 2)
        self.nb = len(e) - 1
        order = np.argsort(self.bin, kind="stable")
        self.order = order
        self.splits = np.searchsorted(self.bin[order], np.arange(1, self.nb))
        self.rmid = np.array([self.re.ravel()[ix].mean() if len(ix) else np.nan for ix in np.split(order, self.splits)])
        self.nin = np.array([len(ix) for ix in np.split(order, self.splits)])
        self.outer = self.r > 4.2 / PIX

    def binstat(self, img, fn):
        f = img.ravel()
        return np.array([fn(f[ix]) if len(ix) else np.nan for ix in np.split(self.order, self.splits)])

    def interp(self, prof):
        ok = np.isfinite(prof) & np.isfinite(self.rmid)
        if ok.sum() < 2:
            return np.zeros((S, S))
        return np.interp(self.re, self.rmid[ok], prof[ok])


def _nanmed(v):
    v = v[np.isfinite(v)]
    return np.median(v) if v.size else np.nan


def _nanmad(v):
    v = v[np.isfinite(v)]
    if v.size < 3:
        return np.nan
    return 1.4826 * np.median(np.abs(v - np.median(v)))


def model_resid(img, g):
    """returns residual, per-pixel noise map, profile, per-bin noise, Fcorr"""
    prof = g.binstat(img, _nanmed)
    mod = g.interp(prof)
    mod[g.re < 0.5] = np.nan_to_num(img[g.re < 0.5])
    res = img - mod
    so = _nanmad(res[g.outer])
    if not np.isfinite(so) or so <= 0:
        return None
    sb = g.binstat(res, _nanmad)
    sb = np.where(np.isfinite(sb), np.maximum(sb, so), so)
    sb[0] = sb[1] if len(sb) > 1 else so
    sig = np.maximum(g.interp(sb), so)
    # noise correlation factor from 6x6 block sums in the outer region
    r = np.where(g.outer & np.isfinite(res), res, np.nan)
    n = S // 6
    b = r[: n * 6, : n * 6].reshape(n, 6, n, 6).swapaxes(1, 2).reshape(n, n, 36)
    full = np.isfinite(b).all(axis=2)
    bs = b.sum(axis=2)[full]
    fc = (_nanmad(bs) ** 2 / (36 * so * so)) if bs.size >= 20 else 2.8
    fc = float(np.clip(fc, 1.0, 8.0)) if np.isfinite(fc) else 2.8
    return dict(res=res, sig=sig, prof=prof, sb=sb, so=so, fc=fc, mod=mod)


def seg_measure(mask, Ds, g):
    w = np.where(mask, np.clip(Ds, 0, None), 0.0)
    t = w.sum()
    x, y = (w * g.dx).sum() / t, (w * g.dy).sum() / t
    r = np.hypot(x, y); th = np.degrees(np.arctan2(y, x))
    ddx, ddy = g.dx - x, g.dy - y
    sxx, syy, sxy = (w * ddx * ddx).sum() / t, (w * ddy * ddy).sum() / t, (w * ddx * ddy).sum() / t
    tr, det = sxx + syy, sxx * syy - sxy * sxy
    d = np.sqrt(max(tr * tr / 4 - det, 0))
    l1, l2 = tr / 2 + d, max(tr / 2 - d, 1e-3)
    elong = np.sqrt(l1 / l2)
    phi = np.degrees(0.5 * np.arctan2(2 * sxy, sxx - syy))
    tau = abs(((phi - (th + 90)) + 90) % 180 - 90)
    a = np.sort(g.th[mask] % 360)
    if a.size > 1:
        gaps = np.diff(np.concatenate([a, [a[0] + 360]]))
        dth = 360 - gaps.max()
    else:
        dth = 0.0
    wr = np.sqrt((w * (g.r - (w * g.r).sum() / t) ** 2).sum() / t)
    # polar shape about the galaxy centre: tangential and radial rms extents (px), PSF+smoothing (2.1 px rms) removed in quadrature
    dang = np.radians(((g.th - th + 180) % 360) - 180)
    lt = np.sqrt((w * (g.r * dang) ** 2).sum() / t)
    lt_d = np.sqrt(max(lt * lt - PSF_RMS ** 2, 0.25)); wr_d = np.sqrt(max(wr * wr - PSF_RMS ** 2, 0.25))
    ep = lt_d / wr_d
    rr = g.r[mask]
    return dict(dr=float(rr.max() - rr.min()), lt=lt, ep=ep, x=x, y=y, r=r, th=th, elong=elong, tau=tau, dth=dth, wr=wr, npix=int(mask.sum()), a=np.sqrt(l1), b=np.sqrt(l2))


def best_geom(img):
    """Geometry with the axis ratio refined: the moment estimate is PSF-rounded, so q is chosen on a grid to minimise the
    summed |residual| of the elliptical-median model between 0.2" and 2.5" in the detection filter."""
    xc, yc, q0, pa = geometry(img)
    im = img.astype(np.float64)
    best = None
    for q in (1.0, 0.9, 0.8, 0.7, 0.6, 0.5, 0.4, 0.3, 0.22):
        g = Geom(xc, yc, q, pa)
        prof = g.binstat(im, _nanmed)
        res = im - g.interp(prof)
        m = (g.r >= 0.2 / PIX) & (g.r <= 2.5 / PIX) & np.isfinite(res)
        v = np.abs(res[m]).sum()
        if best is None or v < best[0]:
            best = (v, g)
    return best[1]


def analyze(cut, filts, detf="f158", mode="real", keep_maps=False, geom=None, also=()):
    """cut: [nf, 3, S, S] (full, A, B). returns dict(grade, segs(list of dict), ring_b, maps...) or None."""
    filts = list(filts)
    di = filts.index(detf)
    if not np.isfinite(cut[di, 0]).mean() > 0.9:
        return None
    g = geom if geom is not None else best_geom(cut[di, 0])
    use = [i for i in range(len(filts)) if np.isfinite(cut[i, 0]).mean() > 0.9]
    blue_i = None
    for bf in ("f062", "f087", "f106", "f129"):
        if bf in filts and filts.index(bf) in use:
            blue_i = filts.index(bf); break
    if blue_i is None:
        return None
    bname = filts[blue_i]
    M = {}
    for i in use:
        for h in range(3):
            im = cut[i, h]
            if np.isfinite(im).mean() > 0.9:
                m = model_resid(im.astype(np.float64), g)
                if m is not None:
                    M[(i, h)] = m
    if (di, 0) not in M or (blue_i, 0) not in M:
        return None
    use = [i for i in use if (i, 0) in M]
    if mode == "Q":                       # quarter-turn control: rotate the bluest filter's residual (all stacks) about the centre
        for h in range(3):
            if (blue_i, h) in M:
                m = dict(M[(blue_i, h)]); m["res"] = np.rot90(m["res"]); m["sig"] = np.rot90(m["sig"]); m["mod"] = np.rot90(m["mod"]); M[(blue_i, h)] = m
    D0 = np.zeros((S, S)); good = np.ones((S, S), bool)
    for i in use:
        z = M[(i, 0)]["res"] / M[(i, 0)]["sig"]
        good &= np.isfinite(z)
        D0 += np.nan_to_num(z)
    D0 /= np.sqrt(len(use))
    Ds = ndimage.gaussian_filter(D0, 1.5)
    so = _nanmad(Ds[g.outer & good])
    sb = g.binstat(np.where(good, Ds, np.nan), _nanmad)
    sb = np.where(np.isfinite(sb), np.maximum(sb, so), so)
    Ds = Ds / np.maximum(g.interp(sb), so)
    Ds[~good] = 0
    lab, n = ndimage.label(Ds > GROW, structure=np.ones((3, 3)))
    if n:
        mx = ndimage.maximum(Ds, lab, index=np.arange(1, n + 1))
        keep = np.zeros(n + 1, bool); keep[1:] = mx >= SEED
        lab = np.where(keep[lab], lab, 0)
    core = g.r <= 0.6 / PIX
    cb, cr = np.nansum(cut[blue_i, 0][core]), np.nansum(cut[di, 0][core])
    gcol = -2.5 * np.log10(cb / cr) if (cb > 0 and cr > 0) else np.nan
    fcm = float(np.mean([M[(i, 0)]["fc"] for i in use]))
    segs = []
    if n:
        sl = ndimage.find_objects(lab)
        for k in range(1, n + 1):
            mk = lab == k
            npx = int(mk.sum())
            if npx < 12:
                continue
            s = seg_measure(mk, Ds, g)
            if not (RMIN <= s["r"] <= RMAX):
                continue
            s["sn_det"] = D0[mk].sum() / np.sqrt(npx * fcm)
            s["peak"] = Ds[mk].max()
            nsig = 0; half_ok = False
            for i in use:
                m = M[(i, 0)]
                fl = m["res"][mk].sum(); er = np.sqrt((m["sig"][mk] ** 2).sum() * m["fc"])
                s["f_" + filts[i]] = fl * NJY; s["e_" + filts[i]] = er * NJY; s["sn_" + filts[i]] = fl / er
                nsig += fl / er >= 3
                hs = []
                for h in (1, 2):
                    if (i, h) in M:
                        mh = M[(i, h)]
                        hs.append(mh["res"][mk].sum() / np.sqrt((mh["sig"][mk] ** 2).sum() * mh["fc"]))
                    else:
                        hs.append(np.nan)
                s["snA_" + filts[i]], s["snB_" + filts[i]] = hs
                if hs[0] >= 3 and hs[1] >= 3:
                    half_ok = True
            s["nsig"] = int(nsig); s["half_ok"] = bool(half_ok)
            s["signif"] = bool(s["sn_det"] >= 5 and (nsig >= 2 or half_ok))
            fb, eb = s["f_" + bname], s["e_" + bname]; fr, er_ = s["f_" + detf], s["e_" + detf]
            mb = M[(blue_i, 0)]["mod"][mk].sum(); mr = M[(di, 0)]["mod"][mk].sum()
            mcol = -2.5 * np.log10(mb / mr) if (mb > 0 and mr > 0) else np.nan
            if fb > 0 and fr > 0:
                col = -2.5 * np.log10(fb / fr); ecol = 1.0857 * np.hypot(eb / fb, er_ / fr)
            elif fb > 0:
                col = -99.0; ecol = 9.0
            else:
                col = 99.0; ecol = 9.0
            s["col"] = col; s["ecol"] = ecol; s["mcol"] = mcol
            # amendment 4: reference colour is the galaxy's own r<0.6" aperture colour (the model is noise beyond ~2")
            dcol = col - gcol if np.isfinite(gcol) and abs(col) < 90 else (-99.0 if col < -90 else 99.0 if col > 90 else np.nan)
            s["dcol"] = dcol
            thr = BLUE_THR[bname]
            blue = (dcol <= thr) or (fr < er_ and fb / eb >= 3)
            red = (dcol >= -thr and dcol < 90) or (fb < eb and fr / er_ >= 3)
            s["blue"] = bool(blue); s["red"] = bool(red)
            segs.append(s)
    def _grade(mode, segs):
        cflag = "red" if mode == "X" else "blue"
        for s in segs:
            s["curv"] = s["b"] / max(s["wr"], 1e-3)
            s["tang"] = bool(s["ep"] >= 2.0 and s["dth"] >= 30)                     # tangential, long
            s["radial"] = bool(s["ep"] <= 0.5 and s["dr"] >= 0.5236 * s["r"])      # control R: same elongation and length, radial
            s["cand"] = bool(s["signif"] and s[cflag])
            if mode == "R":
                s["arc"] = bool(s["cand"] and s["radial"])
            else:
                s["arc"] = bool(s["cand"] and s["tang"] and s["curv"] >= 1.0)
            s["arc_nocurv"] = bool(s["cand"] and s["tang"])
            s["counter"] = False; s["pair"] = False
        copp = 90.0 if mode == "Q" else 180.0

        def is_counter(s1, s2, tol, frt):
            d = abs(((s2["th"] - s1["th"]) % 360))
            d = min(d, 360 - d)
            if abs(d - copp) > tol:
                return False
            if abs(s1["col"]) < 90 and abs(s2["col"]) < 90:
                if abs(s1["col"] - s2["col"]) > max(0.4, 2 * np.hypot(s1["ecol"], s2["ecol"])):
                    return False
            if not (0.4 / PIX <= 0.5 * (s1["r"] + s2["r"]) <= 3.0 / PIX):
                return False
            so_, si_ = (s1, s2) if s1["r"] >= s2["r"] else (s2, s1)
            fo = sum(max(so_.get("f_" + f, 0), 0) for f in (bname, detf)); fi = sum(max(si_.get("f_" + f, 0), 0) for f in (bname, detf))
            if fo <= 0 or fi <= 0:
                return False
            pred = so_["r"] / max(si_["r"], 1e-3)
            return (1 / frt) <= (fo / fi) / pred <= frt

        cands = [s for s in segs if s["cand"]]
        gradeA = gradeB = False
        for s1 in cands:
            if s1["arc"]:
                gradeB = True
                for s2 in cands:
                    if s2 is not s1 and is_counter(s1, s2, 30.0, 3.0):
                        s1["counter"] = True; gradeA = True
        for i in range(len(cands)):
            for j in range(i + 1, len(cands)):
                a_, b_ = cands[i], cands[j]
                elo = max(a_["ep"], b_["ep"]) >= 1.5 if mode != "R" else min(a_["ep"], b_["ep"]) <= 1 / 1.5
                if elo and is_counter(a_, b_, 20.0, 2.5):
                    a_["pair"] = b_["pair"] = True; gradeB = True
        # ring (a)
        bs = cands
        ring_a = False
        for s0 in bs:
            sel = [s for s in bs if abs(s["r"] - s0["r"]) <= 0.2 * s0["r"]]
            cov = sum(s["dth"] for s in sel)
            if cov >= 180 and (len(sel) >= 2 or s0["dth"] >= 180):
                ring_a = True
        # ring (b): profile bump of the bluest filter over scaled detection-filter profile
        mb_, mr_ = M[(blue_i, 0)], M[(di, 0)]
        pb, pr = mb_["prof"], mr_["prof"]
        eb_ = mb_["sb"] * np.sqrt(mb_["fc"]) * 1.2533 / np.sqrt(np.maximum(g.nin, 1))
        er2 = mr_["sb"] * np.sqrt(mr_["fc"]) * 1.2533 / np.sqrt(np.maximum(g.nin, 1))
        rm = g.rmid
        fit = (rm >= 0.30 / PIX) & (rm <= 4.0 / PIX) & (pr > 5 * er2) & (pb > 0)
        ring_b = 0.0; ring_r = np.nan; ring_b_ok = False
        if fit.sum() >= 5:
            xk, yk = np.log(rm[fit]), np.log(pb[fit] / pr[fit])
            wk = np.ones(xk.size, bool)
            ek = np.hypot(eb_[fit] / pb[fit], er2[fit] / pr[fit])
            for _ in range(3):
                if wk.sum() < 3:
                    break
                cf = np.polyfit(xk[wk], yk[wk], 1, w=1 / np.maximum(ek[wk], 0.01))
                rs = (yk - np.polyval(cf, xk)) / np.maximum(ek, 0.01)
                wk = rs < 2.0
            kfit = np.exp(np.polyval(cf, np.log(np.maximum(rm, 1e-3))))
            exc = pb - kfit * np.where(pr > 5 * er2, pr, np.where(np.isfinite(pr), np.clip(pr, 0, None), 0))
            sbump = exc / np.maximum(eb_, 1e-12)
            rng = (rm >= RMIN) & (rm <= 3.0 / PIX)
            idx = np.nonzero(rng)[0]
            for j in idx:
                if np.isfinite(sbump[j]) and sbump[j] > ring_b:
                    adj = max(sbump[j - 1] if j > 0 else -9, sbump[j + 1] if j + 1 < len(sbump) else -9)
                    if adj >= 3:
                        ring_b = float(sbump[j]); ring_r = float(rm[j])
            ring_b_ok = ring_b >= 5
        if mode == "X":
            ring_b_ok = False; ring_b = 0.0     # profile test is defined for a blue excess only
        if mode in ("R",):
            ring_a = False; ring_b_ok = False; ring_b = 0.0
        if ring_a:
            gradeA = True
        if ring_b >= 7:
            gradeB = True
        grade = "A" if gradeA else "B" if gradeB else "N"
        pri = max([s["sn_det"] for s in segs if s["arc"] or s["pair"]] + [ring_b if ring_b >= 7 else 0.0, 0.0])
        return dict(grade=grade, pri=float(pri), ring_a=bool(ring_a), ring_b=ring_b, ring_r=ring_r, bs=bs,
                    narc=sum(s["arc"] for s in segs), npair=sum(s["pair"] for s in segs), narc_nocurv=sum(s["arc_nocurv"] for s in segs))

    alt = {}
    import copy
    for m2 in also:
        r2 = _grade(m2, copy.deepcopy(segs))
        s2 = r2.pop("bs"); r2.pop("ring_r")
        alt[m2] = r2
    gr = _grade(mode, segs)
    grade, pri, ring_a, ring_b, ring_r, bs = gr["grade"], gr["pri"], gr["ring_a"], gr["ring_b"], gr["ring_r"], gr["bs"]
    out = dict(pri=float(pri), npair=sum(s["pair"] for s in segs), narc_nocurv=sum(s["arc_nocurv"] for s in segs), gcol=gcol, grade=grade, segs=segs, ring_a=bool(ring_a), ring_b=ring_b, ring_r=ring_r * PIX if np.isfinite(ring_r) else np.nan,
               xc=g.xc, yc=g.yc, q=g.q, pa=np.degrees(g.pa), bname=bname, nuse=len(use), narc=sum(s["arc"] for s in segs),
               nsig=sum(s["signif"] for s in segs))
    if keep_maps:
        out["Ds"] = Ds; out["lab"] = lab; out["M"] = M; out["use"] = use; out["geom"] = g
    out["alt"] = alt
    return out


# ---------------------------------------------------------------- injection
def sie_alpha(x, y, thE, q):
    """SIE deflection (Kormann et al. 1994), major axis along x, normalised so that q=1 gives an SIS of Einstein radius thE."""
    if q > 0.999:
        r = np.hypot(x, y) + 1e-9
        return thE * x / r, thE * y / r
    qp = np.sqrt(1 - q * q)
    psi = np.sqrt(q * q * x * x + y * y) + 1e-9
    f = thE * np.sqrt(q) / qp
    return f * np.arctan(qp * x / psi), f * np.arctanh(np.clip(qp * y / psi, -0.999999, 0.999999))


def lensed_image(thE, ql, pal, bx, by, reff, qs, pas, xc, yc, over=3):
    """Unconvolved lensed image of an exponential source on the cutout grid (arbitrary flux units, sum = 1).
    Angles in pixels for thE, bx, by, reff; pal, pas in radians. Returns None if the image is empty."""
    n = S * over
    yy, xx = (np.mgrid[0:n, 0:n] + 0.5) / over - 0.5
    dx, dy = xx - xc, yy - yc
    c, s_ = np.cos(pal), np.sin(pal)
    xl, yl = dx * c + dy * s_, -dx * s_ + dy * c
    ax, ay = sie_alpha(xl, yl, thE, ql)
    sx, sy = xl - ax - bx, yl - ay - by
    c2, s2 = np.cos(pas), np.sin(pas)
    u, v = sx * c2 + sy * s2, (-sx * s2 + sy * c2) / qs
    rr = np.hypot(u, v)
    img = np.exp(-1.678 * rr / reff)
    img = img.reshape(S, over, S, over).mean(axis=(1, 3))
    t = img.sum()
    if not np.isfinite(t) or t <= 0:
        return None
    return img / t


def convolve_psf(img, psf):
    from scipy.signal import fftconvolve
    p = np.nan_to_num(psf); p = np.clip(p, 0, None); p = p / p.sum()
    return fftconvolve(img, p, mode="same")
