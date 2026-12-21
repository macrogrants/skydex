from register import *
from photutils.aperture import CircularAperture, CircularAnnulus

ref = np.load("ref.npz")["loc"]


def align(f):
    h = fits.open(f)
    if f.endswith("flc.fits"):
        d, o, w, loc, hdr = hstdat(f)
        d = np.nan_to_num(d, nan=np.nanmedian(d))
    else:
        e = h["SCI"]
        hdr = e.header
        w = WCS(hdr).celestial
        p = topix(w)[0]
        d, o = cut(e.data, p, 640)
        d = np.nan_to_num(d, nan=np.nanmedian(d))
        pos, v = peaks(d, 1.25, 8, 4, maxn=2300)
        loc = toloc(w, pos + o)
    sc = np.sqrt(abs(np.linalg.det(w.pixel_scale_matrix))) * 3600
    A, n, rms = fit_map(ref[:900], loc, lim=2, blur=0.08, minrad=0.065)
    j = hdr["PHOTFLAM"] * hdr["PHOTPLAM"] ** 2 / 2.99792458e18 * 1e29
    print(f, "scale n rms phot", np.round([sc, n, rms, j], 5), A[2].round(3))
    if n < 20:
        return
    g = grid(480, 0.04)
    xy = (
        np.concatenate(
            [topix(w, q @ A[:2] + A[2]) for q in np.array_split(g.reshape(-1, 2), 48)]
        ).reshape(g.shape)
        - o
    )
    z = sample(d, xy) * (0.04 / sc) ** 2 * j
    return z


def ap(z, pts, r):
    a = CircularAperture(pts / 0.04 + 480, r / 0.04)
    b = CircularAnnulus(pts / 0.04 + 480, 0.32 / 0.04, 0.47 / 0.04)
    bk = np.array([np.nanmedian(m.get_values(z)) for m in b.to_mask(method="center")])
    return a.do_photometry(z)[0] - a.area * bk


def colors():
    bands = {
        "B03": "j8d708010_drc.fits",
        "V03": "j8d708020_drc.fits",
        "I03": "j8*flc.fits",
        "g23": "jez*drc.fits",
        "V23": "hst*606w*fits",
        "I23": "jez*flc.fits",
        "Ha25": "hst*657n*fits",
        "Ha01": "hst*658n*fits",
    }
    rc = ref[radius(ref) < 16]
    pts = grid(26, 0.56).reshape(-1, 2)
    pts = pts[(radius(pts) > 1) & (radius(pts) < 13)]
    out = []
    for tag, pattern in bands.items():
        zz = [align(f) for f in folder(pattern)]
        if any(z is None for z in zz):
            continue
        z = np.median(zz, axis=0)
        np.save("deep_" + tag, z)
        peak = gf(z, 1)
        sub = peak[475:486, 475:486]
        yy, xx = np.unravel_index(sub.argmax(), sub.shape)
        print(tag, "peak", np.round(np.array([xx - 5, yy - 5]) * 0.04, 3))
        for r in [0.08, 0.12, 0.17]:
            rate = ap(z, np.array([[0.0, 0.0], [-0.0643, 0.2774]]), r)
            bg = ap(z, pts, r)
            print(tag, r, rate.round(5), mad(bg).round(5))
            out.append([tag, r, *rate, mad(bg)])
    pd.DataFrame(
        out, columns=["band", "radius", "target", "north", "local_mad"]
    ).to_csv("optical_flux.csv", index=False)


if __name__ == "__main__":
    colors()
