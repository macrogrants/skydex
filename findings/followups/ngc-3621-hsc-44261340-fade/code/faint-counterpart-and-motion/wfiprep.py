from register import *
from scipy.signal import fftconvolve
from scipy.optimize import least_squares

# Search near the center of the eight-chip mosaic in each orientation.
s = 0.238
ref = np.load("deep_V23.npy")


def flat(z):
    a = gf(z, 0.8) - gf(z, 4)
    return a


u = grid(64, s)
tmp = sample(gf(ref, 6), 480 + u / 0.04)
tmp = flat(tmp)
tmp = np.clip(tmp / mad(tmp), -3, 7)
tmp -= tmp.mean()


def find(f):
    h = fits.open(f)
    best = []
    for i in [2, 3, 6, 7]:
        a = h[i].data
        o = np.array([1480 if i in (2, 7) else 32, 0 if i in (2, 3) else 3470])
        x, y = o
        tile = a[y : y + 652, x : x + 620].astype(float)
        im = flat(tile)
        im = np.clip(im / mad(im), -3, 7)
        for su, sv in [(1, 1), (-1, 1), (1, -1), (-1, -1)]:
            t = tmp[::sv, ::su]
            c = fftconvolve(im, t[::-1, ::-1], mode="valid")
            yp, xp = np.unravel_index(c.argmax(), c.shape)
            pos = [xp + 64, yp + 64]
            z, _ = cut(im, pos, 64)
            corr = np.corrcoef(t.ravel(), z.ravel())[0, 1]
            best.append((corr, i, su, sv, *list(pos + o)))
    top = sorted(best, reverse=True)[:2]
    print(f, [(round(b[0], 3), *map(int, b[1:])) for b in top], flush=True)
    corr, i, su, sv, x, y = top[0]
    if corr < 0.35:
        return
    a = h[i].data.astype(float)
    sub, o = cut(a, [x, y], 92)
    if sub.shape != (185, 185):
        return
    sub = sub[::sv, ::su]
    d = flat(sub)
    d = np.clip(d / mad(d), -3, 7)
    sel = (radius(u) > 2) & (radius(u) < 14)
    coords = u[sel] / s

    def error(b):
        v = sample(d, 92 + coords @ (np.eye(2) + b[:4].reshape(2, 2)) + b[4:6])
        return v * b[6] - tmp[sel]

    b = least_squares(error, [0.0, 0, 0, 0, 0, 0, 1], loss="soft_l1", f_scale=0.7).x
    print("alignment", b.round(4), mad(error(b)))
    g = grid(380, 0.04)
    aligned = sample(sub, 92 + g / s @ (np.eye(2) + b[:4].reshape(2, 2)) + b[4:6])
    np.save(f[:23], aligned)


for f in folder("WFI.2008*.fits"):
    find(f)
