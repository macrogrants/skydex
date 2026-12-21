from irac import *
from astropy.time import Time


def psflux(d, pts, fw=1.9, fitr=3.3):
    g = grid(round(fitr / 0.6) + 1, s)
    g = g[radius(g) < fitr]
    ps = np.exp(-0.5 * (radius(g) / (fw / 2.355)) ** 2)
    ps *= s * s / (2 * np.pi * (fw / 2.355) ** 2)
    X = np.c_[ps, np.ones(len(ps)), g]
    z = sample(d, (pts[:, None] + g) / s + 95)
    return z @ np.linalg.pinv(X)[0]


def apt(d, pts, r=2.4, cor=1.23):
    p = pts / s + 95
    sky = CircularAnnulus(p, r_in=2.4 / s, r_out=7.2 / s)
    x = CircularAperture(p, r=r / s)
    bkg = np.array(
        [np.nanmedian(m.get_values(d)) for m in sky.to_mask(method="center")]
    )
    return (x.do_photometry(d)[0] - bkg * x.area) * cor


ctrl = grid(8, 4.2).reshape(-1, 2)
ctrl = ctrl[(radius(ctrl) > 6) & (radius(ctrl) < 34)]
pts = np.vstack([[0.0, 0.0], ctrl])


def run():
    result = []
    for band, cor in [(1, 1.215), (2, 1.233)]:
        a = np.load(f"irac{band}.npz")
        t = Time(a["mjd"], format="mjd").decimalyear
        for method in ["ap", "core", "psf"]:
            data = []
            for im in a["diff"]:
                if method == "ap":
                    val = apt(im, pts, 2.4, cor)
                if method == "core":
                    val = apt(im, pts, 1.5, 1.60)
                if method == "psf":
                    val = psflux(im, pts, 1.8, 3.5) * 1.22
                data.append(val)
            data = np.array(data)
            data -= np.median(data[:, 1:], axis=1)[:, None]
            if method == "ap":
                np.savez("temporal%d.npz" % band, year=t, data=data, pts=pts)
            for name, early, late in [
                ("early", t < 2010, t > 2010),
                ("tail", (t > 2014) & (t < 2016), t >= 2016),
                ("ends", (t > 2014) & (t < 2015), t >= 2018),
            ]:
                diff = data[early].mean(axis=0) - data[late].mean(axis=0)
                u = diff[1:]
                result.append(
                    [
                        band,
                        method,
                        name,
                        early.sum(),
                        late.sum(),
                        diff[0],
                        np.median(u),
                        mad(u),
                        np.std(u),
                        *np.percentile(u, [5, 95]),
                        len(u),
                    ]
                )
    df = pd.DataFrame(
        result,
        columns="band method test n1 n2 target median MAD std p05 p95 n_controls".split(),
    )
    df.to_csv("spitzer_tests.csv", index=False)
    print(df.round(2).to_string(index=False))


def longwaves():
    rows = []
    for tag, width in [("I3", 2), ("I4", 2), ("M1", 6.0)]:
        for f in folder("SPITZER_" + tag + "*maic.fits"):
            t, d = load(f)
            sel = pts if tag != "M1" else pts[::3]
            v = psflux(d, sel, width, 1.8 * width)
            rows.append(
                [
                    f,
                    t,
                    width,
                    v[0],
                    np.median(v[1:]),
                    mad(v[1:]),
                    *np.percentile(v[1:], [5, 95]),
                ]
            )
    out = pd.DataFrame(
        rows, columns="file mjd fwhm flux controlmedian scatter p05 p95".split()
    )
    print(out.round(2).to_string(index=False))
    out.to_csv("spitzer_long.csv", index=False)


if __name__ == "__main__":
    run()
    longwaves()
