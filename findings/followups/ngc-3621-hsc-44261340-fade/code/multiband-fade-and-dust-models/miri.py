from register import *
from photutils.aperture import CircularAperture, CircularAnnulus

rows = []
ref = np.load("ref.npz")["loc"]


def miri(band, fwhm, aprad, ins, outs, cor):
    f = folder(f"jw*_f{band}w*fits")[0]
    h = fits.open(f)
    w = WCS(h[1].header).celestial
    p = topix(w)[0]
    d, o = cut(h[1].data, p, 420)
    p -= o
    d *= h[1].header["PIXAR_SR"] * 1e12
    s = np.sqrt(abs(np.linalg.det(w.pixel_scale_matrix))) * 3600
    pos, v = peaks(d, fwhm / s / 2.35, round(fwhm / s * 2 + 1), 3)
    loc = toloc(w, pos + o)
    loc = loc[radius(loc) < 35]
    print(
        "filter",
        band,
        "scale",
        s,
        "maxima",
        len(loc),
        "nearest",
        loc[np.argsort(radius(loc))[:3]],
    )
    for k in [100, 300, 1000]:
        A, n, rms = fit_map(ref[:k], loc, lim=1.2, blur=0.07, minrad=0.11, refine=False)
        print("crossmatch", k, A[2], n, rms)

    def ap(pts, rad, rin, rout, mult=1, mean=False):
        sky = CircularAnnulus(pts, r_in=rin / s, r_out=rout / s)
        bkg = np.array(
            [
                (np.mean if mean else np.median)(m.get_values(d))
                for m in sky.to_mask(method="center")
            ]
        )
        x = CircularAperture(pts, r=rad / s)
        return (x.do_photometry(d)[0] - bkg * x.area) * mult

    for maxr in [6, 12, 20]:
        step = 1.1 if band == 770 else 1.8
        pts = grid(round(maxr / step), step).reshape(-1, 2)
        pts = np.vstack([p, p + pts[(radius(pts) > 2) & (radius(pts) < maxr)] / s])
        for rad, mult in [(0.25, 1.0), (aprad * 0.11, cor)]:
            vals = ap(pts, rad, ins * 0.11, outs * 0.11, mult)
            x = vals[1:]
            x = x[np.isfinite(x)]
            rows.append(
                [
                    band,
                    rad,
                    mult,
                    maxr,
                    vals[0],
                    ap(pts[:1], rad, ins * 0.11, outs * 0.11, mult, True)[0],
                    len(x),
                    mad(x),
                    int((x > vals[0]).sum()),
                ]
            )
            print(
                maxr,
                round(rad, 3),
                "flux, sky median, MAD, std, higher, n, mean-bkg flux",
                np.round(
                    [
                        vals[0],
                        np.median(x),
                        mad(x),
                        np.std(x),
                        (x > vals[0]).sum(),
                        len(x),
                        ap(pts[:1], rad, ins * 0.11, outs * 0.11, mult, True)[0],
                    ],
                    3,
                ),
            )
    for fitr in [1.35, 1.8, 2.3]:
        z, off = cut(d, p, 12)
        xyz = grid(12) * s + (off + 12 - p) * s
        sel = radius(xyz) < fitr * fwhm
        b = np.median(z)

        def fun(u):
            amp, e, n, bg, dx, dy = u
            return (
                bg
                + dx * xyz[..., 0]
                + dy * xyz[..., 1]
                + amp * np.exp(-0.5 * (radius(xyz - [e, n]) / (fwhm / 2.355)) ** 2)
                - z
            )[sel]

        u = least_squares(
            fun,
            [0.4, 0, 0, b, 0, 0],
            bounds=(
                [0, -0.25, -0.25, -np.inf, -np.inf, -np.inf],
                [np.inf, 0.25, 0.25, np.inf, np.inf, np.inf],
            ),
            loss="soft_l1",
            f_scale=0.04,
        ).x
        print(
            "Gaussian + plane offset east, north",
            fitr,
            toloc(w, [o + p + u[1:3] / s])[0],
        )
    g = grid(140, 0.055)
    xy = topix(w, g.reshape(-1, 2)).reshape(g.shape) - o
    np.save(f"miri{band}.npy", sample(np.nan_to_num(d, nan=np.nanmedian(d)), xy))


miri(770, 0.301, 4.22, 8.92, 14.64, 1.442)
miri(2100, 0.685, 7.91, 11.90, 16.07, 1.492)
pd.DataFrame(
    rows,
    columns=[
        "filter_number",
        "aperture_arcsec",
        "aperture_correction",
        "control_radius_arcsec",
        "median_sky_uJy",
        "mean_sky_uJy",
        "n_control",
        "control_MAD_uJy",
        "n_brighter",
    ],
).to_csv("miri.csv", index=False)
