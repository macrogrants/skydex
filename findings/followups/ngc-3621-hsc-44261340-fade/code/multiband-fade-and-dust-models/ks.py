from register import *
from photutils.aperture import CircularAperture, CircularAnnulus

s = 0.12
cen = 165


def img(f):
    return np.nanmedian(np.load(f)["images"], axis=0)


def ph(d, x, r=0.36):
    a = CircularAperture(x, r / s)
    b = CircularAnnulus(x, 0.75 / s, 1.02 / s)
    sky = np.array([np.nanmedian(m.get_values(d)) for m in b.to_mask(method="center")])
    return (a.do_photometry(d)[0] - sky * a.area) * (0.12 / 0.1484) ** 2


def stars(d):
    pos, v = peaks(d - gf(np.nan_to_num(d), 6), 1.2, 9, 5, maxn=300)
    pos = pos[(radius(pos - cen) > 11) & (radius(pos - cen) < 135)]
    return pos


def psf(d, pts):
    stamps = np.array([sample(np.nan_to_num(d), p + grid(9)) for p in pts])
    stamps -= np.median(stamps[:, radius(grid(9)) > 7], axis=1)[:, None, None]
    stamp = np.median(stamps / stamps[:, 9:10, 9:10], axis=0)

    def fn(z):
        return (stamp - (1 + np.sum((grid(9) / z[0]) ** 2, axis=-1)) ** (-z[1])).ravel()

    a, b = least_squares(fn, [3, 2], bounds=((0.1, 1), (50, 100))).x
    return a, b


def deblend(d, pts, ab, both=True, rad=0.54):
    g = grid(7)
    g = g[radius(g) <= rad / s]
    a, b = ab
    values = sample(np.nan_to_num(d), pts[:, None, :] + g)

    def col(p):
        return (1 + np.sum(((g - p / s) / a) ** 2, axis=-1)) ** (-b)

    col1 = col(np.array([0.0, 0.0]))
    col2 = col(np.array([-0.0643, 0.2774]))
    M = (
        np.c_[col1, col2, np.ones(len(g)), g]
        if both
        else np.c_[col1, np.ones(len(g)), g]
    )
    result = np.linalg.lstsq(M, values.T, rcond=None)[0]
    return result


def inf():
    ref = img(folder("stack_2004*Ks*")[0])
    pts = stars(ref)
    ctrl = grid(10, 11).reshape(-1, 2)
    ctrl = ctrl[(radius(ctrl) > 15) & (radius(ctrl) < 111)] + cen
    points = np.vstack([[cen, cen], ctrl, pts])
    idx = 1 + len(ctrl)
    print("stars", len(pts), "control", len(ctrl))
    res = []
    for f in folder("stack*Ks*"):
        d = img(f)
        p = stars(d)
        ab = psf(d, p[:40])
        fwhm = 2 * s * ab[0] * np.sqrt(2 ** (1 / ab[1]) - 1)
        print(f, len(np.load(f)["images"]), "peaks", len(p), "PSF FWHM", round(fwhm, 3))
        for r in [0.30, 0.42, 0.54]:
            post, pre = ph(d, points, r), ph(ref, points, r)
            sel = (pre[idx:] > 45) & (post[idx:] > 0) & np.isfinite(post[idx:])
            ratio = post[idx:][sel] / pre[idx:][sel]
            fac = np.median(ratio)
            delta = pre - post / fac
            print(
                r,
                "nref,rel.scale,scatter,pre,post(sc),delta,delta.mad,dZ,late.mad",
                np.round(
                    [
                        len(ratio),
                        fac,
                        mad(ratio),
                        pre[0],
                        post[0] / fac,
                        delta[0],
                        mad(delta[1:idx]),
                        delta[0] / mad(delta[1:idx]) if mad(delta[1:idx]) else np.nan,
                        mad(post[1:idx]) / fac,
                    ],
                    2,
                ),
            )
            if r == 0.30:
                res.append(
                    [
                        f,
                        len(np.load(f)["images"]),
                        fwhm,
                        r,
                        len(ratio),
                        fac,
                        mad(ratio),
                        pre[0],
                        post[0] / fac,
                        delta[0],
                        mad(delta[1:idx]),
                        mad(post[1:idx]) / fac,
                    ]
                )
        scale_sel = (
            (ph(ref, pts, 0.30) > 45)
            & (ph(d, pts, 0.30) > 0)
            & np.isfinite(ph(d, pts, 0.30))
        )
        sel = scale_sel
        for both in [True, False]:
            vals = deblend(d, points, ab, both)
            refvals = deblend(ref, points, psf(ref, pts[:40]), both)
            rat = vals[0, idx:][sel] / refvals[0, idx:][sel]
            fac = np.median(rat)
            x = vals[0] / fac
            print(
                "deblend?",
                both,
                "gain, early, late, late_noise, neighbour, diff_mad",
                np.round(
                    [
                        fac,
                        refvals[0, 0],
                        x[0],
                        mad(x[1:idx]),
                        vals[1, 0] / fac,
                        mad((refvals[0] - x)[1:idx]),
                    ],
                    2,
                ),
            )
    pd.DataFrame(
        res,
        columns="group n_used fwhm_as radius_as n_controls gain gain_MAD early scaled_epoch delta delta_MAD epoch_MAD".split(),
    ).to_csv("ks.csv", index=False)


if __name__ == "__main__":
    inf()
