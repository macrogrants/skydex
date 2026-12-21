from register import *
import sys


def key(f):
    h = fits.getheader(f)
    return f[6:16], h["ESO INS FILT1 NAME"], h["EXPTIME"]


def sky(fs):
    x = np.array([fits.getdata(f).astype(np.float32) for f in fs])
    med = np.median(x, axis=(1, 2))
    flat = np.median(x / med[:, None, None], axis=0)
    return x - med[:, None, None] * flat


def proc(group, fs):
    ref = np.load("ref.npz")["loc"]
    ims = sky(fs)
    a = []
    for f, d in zip(fs, ims):
        h = fits.getheader(f)
        w = WCS(h).celestial
        p = topix(w)[0]
        if np.any((p < 0) | (p > 1024)):
            continue
        # Remove row and column structure. Keep positive point sources.
        d = d.astype(float) / h["EXPTIME"]
        d -= np.median(d, axis=1)[:, None]
        d -= np.median(d, axis=0)[None, :]
        m = median_filter(d, 3)
        noise = mad(d)
        d = np.where((np.abs(d - m) > 10 * noise + 5 * abs(m)), m, d)
        pos, v = peaks(d, 1.15, 7, 4, maxn=1000)
        loc = toloc(w, pos)
        loc = loc[radius(loc) < 43]
        A, n, rms = fit_map(ref, loc, lim=15, blur=0.20, minrad=0.14)
        q = topix(w, [A[2]])[0]
        print(
            f[6:-5],
            group[1:],
            len(loc),
            np.round(p),
            np.round(q, 1),
            n,
            "%.3f" % rms,
            np.round(A[:2].ravel(), 3),
            flush=True,
        )
        if n < 12 or np.max(abs(A[:2] - np.eye(2))) > 0.025:
            continue
        g = grid(165, 0.12)
        xy = topix(w, g.reshape(-1, 2) @ A[:2] + A[2]).reshape(g.shape)
        cutout = sample(d, xy)
        a.append(cutout)
    if len(a) > 0:
        np.savez("stack_" + "_".join(str(s) for s in group) + ".npz", images=a)


if __name__ == "__main__":
    fs = [f for f in folder("ISAAC*.fits") if key(f)[1] == "Ks"]
    for group in sorted(set(map(key, fs))):
        if len(sys.argv) > 1 and not any(s in str(group) for s in sys.argv[1:]):
            continue
        proc(group, [f for f in fs if key(f) == group])
