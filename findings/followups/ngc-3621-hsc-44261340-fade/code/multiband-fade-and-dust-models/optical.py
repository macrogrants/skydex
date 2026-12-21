from register import *

s = 0.08
g = grid(325, s)
ref = np.load("ref.npz")["loc"]


def reproj(d, o, w, A, sm=0):
    xy = topix(w, g.reshape(-1, 2) @ A[:2] + A[2]).reshape(g.shape) - o
    if sm:
        d = gf(d, sm)
    return sample(d, xy)


def proj_hst(f):
    d, o, w, loc, h = hstdat(f)
    A, n, rms = fit_map(ref, loc, lim=1.0, blur=0.05, minrad=0.038)
    d = np.nan_to_num(d, nan=np.nanmedian(d))
    return reproj(d, o, w, A, 1)


def project(src, d, w, o, sm=0):
    pos, v = peaks(d, 1.1, 7, 3, maxn=800)
    loc = toloc(w, pos + o)
    loc = loc[radius(loc) < 36]
    for b in [0.18, 0.35]:
        A, n, rms = fit_map(ref[:550], loc, lim=10, blur=b, minrad=0.17)
        print(src, len(loc), A.round(3).ravel(), n, round(rms, 3))
        if n > 30 and np.max(abs(A[:2] - np.eye(2))) < 0.05:
            return reproj(d, o, w, A, sm)


def hst():
    for y, pat in [("03", "j8d*flc.fits"), ("23", "jez2x[l,p]*flc.fits")]:
        ims = [
            proj_hst(f)
            for f in folder(pat)
            if "814"
            in str(fits.getheader(f)["FILTER1"]) + str(fits.getheader(f)["FILTER2"])
        ]
        print(y, len(ims))
        np.save("i" + y, np.median(ims, axis=0))


def drc(f):
    h = fits.open(f)
    e = h[1]
    w = WCS(e.header, h).celestial
    p = topix(w)[0]
    d, o = cut(e.data, p, 640)
    d = np.nan_to_num(d, nan=np.nanmedian(d))
    pos, v = peaks(d, 1.5, 9, 5, maxn=1500)
    loc = toloc(w, pos + o)
    A, n, rms = fit_map(ref[:700], loc, lim=1, blur=0.08, minrad=0.06)
    print(f, p, n, rms, A)
    return reproj(d, o, w, A, 1)


def fors():
    for i, f in zip([0, 1, 3], folder("FORS.1999*fits") + folder("FORS2*04-25*5.fits")):
        h = fits.open(f)
        w = WCS(h[0].header).celestial
        p = topix(w)[0]
        if (p < 0).any() or (p > h[0].shape[::-1]).any():
            continue
        d, o = cut(h[0].data, p, 235)
        d -= np.nanmedian(d)
        m = median_filter(d, 3)
        d = np.minimum(d, np.maximum(m * 3.5, m + 1.8 * mad(d)))
        out = project(f, d, w, o)
        if out is not None:
            np.save("fors" + str(i), out)


if __name__ == "__main__":
    fors()
    if not os.path.exists("i03.npy"):
        hst()
    for f in ["j8d708020_drc.fits"]:
        np.save("v03", drc(f))
