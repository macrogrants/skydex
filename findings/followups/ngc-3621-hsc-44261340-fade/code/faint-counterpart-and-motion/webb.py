"""Registration and compact-source fits on the MIRI mosaics and contributing exposures."""

from register import *
from photutils.aperture import CircularAperture, CircularAnnulus
from scipy.ndimage import spline_filter
from scipy.optimize import minimize

ref = np.load("ref.npz")["loc"]
neigh = np.array([-0.0643, 0.2774])


def late_reference():
    ll = []
    for f in folder("jez*flc.fits"):
        d, o, w, loc, h = hstdat(f)
        A, n, rms = fit_map(ref, loc, lim=1, blur=0.05, minrad=0.038)
        ll.append((loc - A[2]) @ np.linalg.inv(A[:2]))
    sep, ids = cKDTree(ll[3]).query(ll[1])
    return (ll[1][sep < 0.04] + ll[3][ids[sep < 0.04]]) * 0.5


def phot(d, pos, r, rr, rr2):
    an = CircularAnnulus(pos, rr, rr2)
    ap = CircularAperture(pos, r)
    bg = np.array([np.nanmean(m.get_values(d)) for m in an.to_mask(method="center")])
    return ap.do_photometry(d)[0] - ap.area * bg


def prepare(band, late):
    global ps, fw, offs, source, sg, shape
    fw, ap, ri, ro, factor = (
        (0.301, 4.22, 8.92, 14.64, 1.442)
        if band == 770
        else (0.685, 7.91, 11.90, 16.07, 1.492)
    )
    f = folder(f"jw*_f{band}w*fits")[0]
    h = fits.open(f)
    w = WCS(h[1].header).celestial
    d, o = cut(h[1].data, topix(w)[0], 420)
    d *= h[1].header["PIXAR_SR"] * 1.0e12
    sg = np.sqrt(abs(np.linalg.det(w.pixel_scale_matrix))) * 3600
    pos, vl = peaks(d, fw / sg / 2.355, round(fw / sg * 2 + 1), 3, 5000)
    loc = toloc(w, pos + o)
    sel = radius(loc) < 34
    pos, loc = pos[sel], loc[sel]
    for catalog in [ref[:350], late, late[:350]]:
        A, n, rms = fit_map(
            catalog, loc, lim=0.35, blur=0.05, minrad=0.105, refine=False
        )
        print(band, "field offset n,median distance", A[2], n, rms)
    offs = A[2]
    sep, ix = cKDTree(late + offs).query(loc)
    tot = phot(d, pos, ap * 0.11 / sg, ri * 0.11 / sg, ro * 0.11 / sg) * factor
    core = phot(d, pos, fw * 0.8 / sg, ri * 0.11 / sg, ro * 0.11 / sg)
    good = (
        (radius(loc) > 2)
        & (tot > np.max([10, 30 if band == 2100 else 10]))
        & (core / tot > 0.35)
        & (core / tot < 0.87)
    )
    if band == 770:
        good &= sep < 0.09
    else:
        good &= core / tot > 0.45
    idx = np.where(good)[0][:32]
    print(
        "empirical templates",
        len(idx),
        "ratios",
        (core[idx] / tot[idx]).round(2),
        "offset",
        np.median(loc[idx] - late[ix[idx]], axis=0),
    )
    # Oversampled point response, oriented east and north, measured from other field peaks
    g = grid(60, sg / 3)
    pts = (
        topix(w, (g[None, :, :, :] + loc[idx, None, None, :]).reshape(-1, 2)).reshape(
            (len(idx), 121, 121, 2)
        )
        - o
    )
    z = sample(np.nan_to_num(d, nan=np.nanmedian(d)), pts)
    z -= np.median(z[:, (radius(g) > ri * 0.11) & (radius(g) < ro * 0.11)], axis=1)[
        :, None, None
    ]
    stamps = z / tot[idx, None, None]
    ps = np.median(stamps, axis=0)
    ps /= (
        phot(
            ps, [[60, 60]], ap * 0.11 / sg * 3, ri * 0.11 / sg * 3, ro * 0.11 / sg * 3
        )[0]
        * factor
        / 9
    )
    print(
        "empirical FWHM and peak",
        sg / 3 * 2 * np.sqrt((ps > ps[60, 60] / 2).sum() / np.pi),
        ps[60, 60],
    )
    np.save(f"profile{band}", ps)
    shape = spline_filter(ps)
    source = loc
    return d, w, o, loc, tot


def profile(x):
    return mc(shape, np.moveaxis(60 + 3 * x[..., ::-1] / sg, -1, 0), prefilter=False)


def design(g, deg=1):
    x, y = g.T
    if deg == 0:
        return np.ones((len(x), 1))
    if deg == 1:
        return np.c_[np.ones(len(x)), x, y]
    return np.c_[np.ones(len(x)), x, y, x * x, x * y, y * y]


def fit(g, z, deg=1, free=True):
    X = design(g, deg)

    def calc(pos):
        a = profile(g - pos)
        m = np.column_stack([a, X])
        b = np.linalg.lstsq(m, z, rcond=None)[0]
        return b[0], np.sum((m @ b - z) ** 2)

    t, e = calc(np.zeros(2))
    b, eb = calc(neigh)
    a = profile(g)
    nn = profile(g - neigh)
    m = np.column_stack([a, nn, X])
    joint = np.linalg.lstsq(m, z, rcond=None)[0]
    xy = minimize(
        lambda u: calc(u)[1],
        [0.05, 0],
        bounds=[(-0.27, 0.27), (-0.27, 0.27)],
        method="L-BFGS-B",
        options={"ftol": 1e-11},
    ).x
    value, err = calc(xy)
    return [*xy, value, t, b, *joint[:2], e, eb, err, np.sqrt(err / len(z))]


def cutstamp(d, w, o, off, rf=1.65, pt=np.zeros(2)):
    p = topix(w, [off + pt])[0] - o
    rr = round(rf * fw / 0.11) + 2
    z, q = cut(d, p, rr)
    g = (
        toloc(w, (grid(rr) + q + rr + o).reshape(-1, 2)).reshape(z.shape + (2,))
        - off
        - pt
    )
    sel = (radius(g - 0.5 * neigh) < rf * fw) & np.isfinite(z)
    return g[sel], z[sel]


def crf_fit(band, loc):
    rows = []
    for f in folder("jw*crf.fits"):
        h = fits.open(f)
        if h[0].header["FILTER"] != "F%dW" % band:
            continue
        w = WCS(h[1].header).celestial
        p = topix(w)[0]
        if np.min(p) < 18:
            continue
        d = h[1].data.astype(float) * h[1].header["PIXAR_SR"] * 1.0e12
        d[(h["DQ"].data & 1) > 0] = np.nan
        # Anchor each dither to nearby peaks in the mosaic with robust median shifts
        pp = topix(w, loc)
        ok = (
            (pp.min(axis=1) > 15)
            & (pp[:, 0] < d.shape[1] - 15)
            & (pp[:, 1] < d.shape[0] - 15)
            & (radius(loc) > 2)
        )
        xx = pp[ok][:260]
        ds = np.array([cut(d, p, 10)[0] for p in xx])
        m = np.nanmedian(ds, axis=(1, 2))
        sm = gf(
            np.where(np.isfinite(ds), ds, m[:, None, None]),
            (0, fw / sg / 2.355, fw / sg / 2.355),
        )
        y, x = np.unravel_index(
            sm[:, 7:14, 7:14].reshape(len(sm), -1).argmax(axis=1), (7, 7)
        )
        j = np.arange(len(sm))
        x += 7
        y += 7
        c = sm[j, y, x]
        dx, dy = [
            0.5 * (lo - hi) / (lo + hi - 2 * c)
            for lo, hi in [
                (sm[j, y, x - 1], sm[j, y, x + 1]),
                (sm[j, y - 1, x], sm[j, y + 1, x]),
            ]
        ]
        deltas = (
            toloc(w, np.round(xx) - 10 + np.c_[x + dx, y + dy]) - loc[ok][: len(xx)]
        )
        sub = deltas[radius(deltas) < 0.13]
        shift = np.median(sub, axis=0)
        g, z = cutstamp(d, w, np.zeros(2), offs + shift)
        row = fit(g, z)
        print("dither", f[:25], len(sub), shift.round(3), len(z), np.round(row, 3))
        rows.append([band, f, len(sub), *shift, len(z), *row])
    return rows


cols = [
    "east",
    "north",
    "flux_free",
    "target_only",
    "neighbor_only",
    "target_joint",
    "neighbor_joint",
    "sse_target",
    "sse_neighbor",
    "sse_free",
    "rms",
]
if __name__ == "__main__":
    late = late_reference()
    rows = []
    sensitivity = []
    for band in [770, 2100]:
        d, w, o, loc, tot = prepare(band, late)
        for rf in [1.35, 1.65, 2.1]:
            for deg in [0, 1, 2]:
                g, z = cutstamp(d, w, o, offs, rf)
                row = fit(g, z, deg)
                sensitivity.append([band, rf, deg, *row])
                print("mosaic", rf, deg, np.round(row, 3))
        rows.extend(crf_fit(band, loc))
    pd.DataFrame(
        rows, columns=["band", "file", "ties", "dx", "dy", "pixels"] + cols
    ).to_csv("dithers.csv", index=False)
    pd.DataFrame(sensitivity, columns=["band", "radius_fwhm", "degree"] + cols).to_csv(
        "webb_fits.csv", index=False
    )
