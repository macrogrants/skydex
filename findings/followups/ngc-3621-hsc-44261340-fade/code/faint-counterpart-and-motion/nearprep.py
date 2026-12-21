from isaac import *
from photutils.aperture import CircularAperture, CircularAnnulus

cat = pd.read_csv("twomass.csv")
ref = np.load("ref.npz")["loc"]


def sky_off(fs):
    if not fs[0].startswith("ISAAC"):
        return sky(fs)
    x = np.array([fits.getdata(f).astype(float) for f in fs])
    med = np.median(x, axis=(1, 2))
    off = np.array(
        [
            np.max(np.abs(topix(WCS(fits.getheader(f)).celestial)[0] - 512)) > 520
            for f in fs
        ]
    )
    assert off.sum() >= 2
    return x - med[:, None, None] * np.median(x[off] / med[off, None, None], axis=0)


def near(fs, keytag):
    data = sky_off(fs)
    out = []
    scale = 0.293 if "ONTT" in fs[0] else 0.1484
    for f, d in zip(fs, data):
        h = fits.getheader(f)
        w = WCS(h).celestial
        p = topix(w)[0]
        if min(p) < 0 or max(p) > 1024:
            continue
        d = d.astype(float) / h["EXPTIME"]
        d -= np.median(d, axis=1)[:, None]
        d -= np.median(d, axis=0)[None, :]
        m = median_filter(d, 3)
        d = np.where(abs(d - m) > 10 * mad(d) + 5 * abs(m), m, d)
        pos, v = peaks(d, 1.0, 7, 4, maxn=1300)
        loc = toloc(w, pos)
        loc = loc[radius(loc) < 55]
        A, n, rms = fit_map(
            ref,
            loc,
            lim=9,
            blur=0.22 if scale > 0.2 else 0.20,
            minrad=0.235 if scale > 0.2 else 0.14,
        )
        q = topix(w, [A[2]])[0]
        print(
            f,
            "scale",
            np.round(w.pixel_scale_matrix * 3600, 2).ravel(),
            n,
            round(rms, 3),
            q.round(2),
            A.flatten().round(3),
            flush=True,
        )
        if (
            (scale > 0.2 and (n < 26 or rms > 0.128))
            or n < 8
            or max(abs((A[:2] - np.eye(2)).ravel())) > 0.05
        ):
            continue
        g = grid(199, 0.10)
        xy = topix(w, g.reshape(-1, 2) @ A[:2] + A[2]).reshape(g.shape)
        im = sample(d, xy) * (0.1 / scale) ** 2
        out.append(im)
        np.savez("near_" + f + ".npz", image=im, A=A)
    if out:
        np.savez(keytag + ".npz", data=out)


if __name__ == "__main__":
    for band in ["Ks", "H", "J"]:
        fs = [f for f in folder("ONTT*.fits") if key(f)[1] == band]
        if fs:
            near(fs, "sofi_" + band)
        fs = [f for f in folder("ISAAC.2004*fits") if key(f)[1] == band]
        near(fs, "jan04_" + band)
