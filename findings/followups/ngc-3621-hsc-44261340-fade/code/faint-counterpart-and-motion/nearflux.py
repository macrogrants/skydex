from nearprep import *
from scipy.optimize import minimize_scalar
from scipy.signal import fftconvolve
from ks import img
import warnings

warnings.simplefilter("ignore")


def ap(d, p, r, r1=0.72, r2=0.95, sc=0.1):
    a = CircularAperture(p, r / sc)
    b = CircularAnnulus(p, r1 / sc, r2 / sc)
    bk = np.array([np.nanmedian(m.get_values(d)) for m in b.to_mask(method="center")])
    return a.do_photometry(d)[0] - a.area * bk


def calib(band):
    fs = [f for f in folder("ISAAC.2004*.fits") if key(f)[1] == band]
    stars = cat[
        (cat.ph_qual.isin(["AAA", "ABB", "ABC"])) & (cat.cc_flg.astype(str) == "000")
    ].copy()
    ll = (stars[["ra", "dec"]].values - coord) * conv
    field = grid(11, 13).reshape(-1, 2)
    field = field[(radius(field) > 20) & (radius(field) < 145)] + 199
    k = band[0].lower() + "_m"
    zeroflux = dict(J=1594, H=1024, Ks=666.7)[band]
    for f, img0 in zip(fs, sky_off(fs)):
        if not os.path.isfile("near_" + f + ".npz"):
            continue
        inp = np.load("near_" + f + ".npz")
        z = inp["image"]
        A = inp["A"]
        h = fits.getheader(f)
        w = WCS(h).celestial
        d = img0.astype(float) / h["EXPTIME"]
        d -= np.median(d, axis=1)[:, None]
        d -= np.median(d, axis=0)[None, :]
        p = topix(w, ll @ A[:2] + A[2])
        ids = np.where((p.min(1) > 12) & (p.max(1) < 1011))[0]
        # Local centroid from lightly smoothed frames
        xy = []
        for ii in ids:
            st, q = cut(d, p[ii], 7)
            y, x = np.unravel_index(gf(st, 1.0).argmax(), st.shape)
            xy.append(np.array([x, y]) + q)
        for r in [0.25, 0.30, 0.40, 0.50]:
            sig = ap(d, xy, r, sc=0.1484)
            mag = stars[k].values[ids]
            keep = (mag > 13.2) & (sig > 0) & (radius(np.array(xy) - p[ids]) < 4)
            zp = mag[keep] + 2.5 * np.log10(sig[keep])
            conv1 = zeroflux * 1e6 * 10 ** (-0.4 * np.median(zp))
            flux = ap(z, np.vstack([[199, 199], field]), r) * conv1
            yield [band, f, r, len(zp), np.median(zp), mad(zp), flux[0], mad(flux[1:])]


def sofi():
    a = np.load("sofi_Ks.npz")["data"]
    g = grid(199, 0.1)
    r = radius(g)
    fit = (r > 1.6) & (r < 9) & (np.indices(r.shape) % 2 == 0).all(axis=0)
    for year, ff in [
        ("2004", "stack_2004*.npz"),
        ("2013", "stack_2013-01-02*10.0.npz"),
    ]:
        old = np.nan_to_num(img(folder(ff)[0]))
        d = np.nan_to_num(sample(old, g / 0.12 + 165))
        d = d - gf(d, 11)
        for subset, arr in [("all", a), ("first", a[:9]), ("second", a[9:])]:
            z = np.nanmedian(arr, axis=0)
            z = np.nan_to_num(z)
            z -= gf(z, 11)

            def sol(s, ret=False):
                q = gf(d, s)
                X = np.array([q, *np.gradient(q), np.ones_like(q)])
                m = X[:, fit].T
                y = z[fit]
                b = np.linalg.lstsq(m, y, rcond=None)[0]
                for _ in range(4):
                    err = m @ b - y
                    wt = (1 + (err / (3 * mad(err))) ** 2) ** (-0.5)
                    b = np.linalg.lstsq(m * wt[:, None], y * wt, rcond=None)[0]
                if ret:
                    return z - np.einsum("ijk,i->jk", X, b), b
                return mad(y - m @ b)

            s = minimize_scalar(sol, bounds=(1, 6), method="bounded").x
            delta, b = sol(s, True)
            pix = grid(15, 0.1)
            psf = np.exp(-0.5 * (radius(pix) / np.hypot(s * 0.1, 0.16)) ** 2)
            psf -= psf.mean()
            matched = fftconvolve(delta, psf, mode="same") / (psf * psf).sum()
            base = gf(d, s)[199, 199] * b[0]
            ref0 = sample(
                np.nan_to_num(img(folder("stack_2004*.npz")[0])), g / 0.12 + 165
            )
            early = (
                gf(np.nan_to_num(ref0) - gf(np.nan_to_num(ref0), 11), s)[199, 199]
                * b[0]
            )
            print(
                "SOFI vs",
                year,
                subset,
                "s,b,delta,template peak,relative diff,scatter",
                np.round(
                    [
                        s,
                        *b,
                        matched[199, 199],
                        base,
                        matched[199, 199] / early,
                        mad(matched[fit]) / early,
                    ],
                    3,
                ),
            )
            np.savez(
                "sofi_" + year + "_" + subset + ".npz",
                z=z,
                delta=delta,
                matched=matched,
            )


if __name__ == "__main__":
    out = pd.DataFrame(
        [x for b in ["J", "H", "Ks"] for x in calib(b)],
        columns="band file radius nstars zp zp_mad flux field_mad".split(),
    )
    out.to_csv("nearflux.csv", index=False)
    print(
        out.groupby(["band", "radius"])[["nstars", "zp", "zp_mad", "flux", "field_mad"]]
        .median()
        .round(2)
    )
    sofi()
