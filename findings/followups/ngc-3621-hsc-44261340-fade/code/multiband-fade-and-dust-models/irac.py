from sky_utils import *
from scipy.ndimage import shift, spline_filter
from photutils.aperture import CircularAperture, CircularAnnulus

s = 0.6
g = grid(95, s)
rr = radius(g)
inside = (rr > 5) & (rr < 42)
# Physical projected area in sr times 10^12
scale = 1e12 * (s / 206264.806) ** 2


def load(f):
    h = fits.getheader(f)
    w = WCS(h).celestial
    p = topix(w)[0]
    d, o = cut(fits.getdata(f), p, 143)
    xy = topix(w, g.reshape(-1, 2)).reshape(g.shape) - o
    d = sample(np.nan_to_num(d, nan=np.nanmedian(d)), xy) * scale
    return h["MJD_OBS"], d - np.median(d[inside])


def align(im, template):
    # match structures on 1-5'' scales. Exclude target.
    sig = 2.1 / s
    a = im - gf(im, sig)
    b = template - gf(template, sig)
    b = b[inside]
    a = spline_filter(a)
    pos = (g[inside] / s + 95)[:, ::-1].T

    def residual(u):
        return mc(a, pos + u[:2, None], prefilter=False) * u[2] - b

    z = least_squares(residual, [0, 0, 1], loss="soft_l1", f_scale=0.15, ftol=1e-6).x
    return (shift(im, -z[:2])), z


def ap(d, pts, r):
    cent = pts / s + 95
    sky = CircularAnnulus(cent, r_in=4.2 / s, r_out=6.0 / s)
    bkg = np.array(
        [np.nanmedian(m.get_values(d)) for m in sky.to_mask(method="center")]
    )
    x = CircularAperture(cent, r=r / s)
    return x.do_photometry(d)[0] - bkg * x.area


def center(d):
    sub = rr < 2.5
    xy = g[sub]
    v = d[sub] - np.median(d[sub])

    def res(u):
        return u[0] * np.exp(-0.5 * (radius(xy - u[1:3]) / u[3]) ** 2) + u[4] - v

    u = least_squares(
        res,
        [v.max(), 0, 0, 0.83, 0],
        bounds=([0, -1.5, -1.5, 0.5, -10], [100, 1.5, 1.5, 1.5, 10]),
    ).x
    return u[1:3], u[3]


if __name__ == "__main__":
    for band in [1, 2]:
        data = sorted(
            [(t, f, d) for f in folder(f"SPITZER_I{band}_*fits") for t, d in [load(f)]]
        )
        times, files, ims = map(np.array, zip(*data))
        warm = times > 56000
        template = np.median(ims[warm], axis=0)
        for _ in range(2):
            pairs = [align(i, template) for i in ims]
            fields, coeff = map(np.array, zip(*pairs))
            template = np.median(fields[warm], axis=0)
        dif = fields - template
        print("band", band, "shifts+gains", coeff[:2], np.median(coeff[warm], 0))
        ctrl = grid(8, 4.2).reshape(-1, 2)
        ctrl = ctrl[(radius(ctrl) > 6.0) & (radius(ctrl) < 34)]
        pts = np.vstack([[0, 0], ctrl])
        rows = []
        for t, f, d, z in zip(times, files, dif, coeff):
            vals = ap(d, pts, 1.5)
            rows.append([t, f, *z, vals[0], mad(vals[1:]), ap(d, pts[:1], 2.4)[0]])
        df = pd.DataFrame(
            rows,
            columns=[
                "mjd",
                "file",
                "dy_px",
                "dx_px",
                "diagnostic_gain",
                "ap15_uJy",
                "MAD15_uJy",
                "ap24_uJy",
            ],
        )
        df.to_csv(f"irac{band}.csv", index=False)
        print(df.iloc[:, [0, 5, 6, 7]].round(2).to_string(index=False))
        for label, a in [
            ("first", dif[0]),
            ("second", dif[1]),
            ("both", dif[~warm].mean(0)),
            ("tail", dif[warm & (times < 57388)].mean(0) - dif[times > 57388].mean(0)),
        ]:
            print(label, "center", center(a))
            for r in [1.5, 2.4, 3.6]:
                v = ap(a, pts, r)
                c = v[1:]
                print(
                    r,
                    "flux,ctrl median, mad, std, rank, total",
                    np.round([v[0], np.median(c), mad(c), np.std(c)], 2),
                    (c > v[0]).sum(),
                    len(c),
                )
        np.savez(
            f"irac{band}.npz", diff=dif, fields=fields, template=template, mjd=times
        )
