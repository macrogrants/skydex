from rv import *
from boot import D, groups
from scipy.optimize import brentq
from scipy.stats import chi2

P, a, I, O, phi = fit(D, 84, 86)[:5]
ab = calc()


def rvmodel(p, f=P, ph=phi):
    return p[0] - p[1] * np.cos(2 * np.pi * t / f + np.deg2rad(ph))


def fitK(ab, sel=1, p=P, ph=phi):
    def fun(x):
        return -power(ab, rvmodel(x, p, ph), sel)

    h = minimize(fun, [-80, 10], method="L-BFGS-B", bounds=[(-120, -45), (-40, 40)])
    return h.x


def prof(ab, ks, sel=1, p=P, ph=phi):
    def cost(k):
        return minimize_scalar(
            lambda g: -power(ab, rvmodel([g, k], p, ph), sel),
            bounds=(-115, -55),
            method="bounded",
        ).fun

    return np.array([cost(k) for k in ks])


def blind(ab):
    # coarse regular frequency scan and iterative 3D optimization per frequency
    f = np.arange(0.001, 0.5, 1 / (10 * np.ptp(t)))

    def val(V):
        j = np.arange(N)
        pos = V - vel[0]
        k = np.clip(pos.astype(int), 1, len(vel) - 3)
        h = pos - k
        U = ab[:, j, k]
        b = 0.5 * (ab[:, j, k + 1] - ab[:, j, k - 1])
        d = ab[:, j, k + 1] + ab[:, j, k - 1] - 2 * U
        A, B = U + h * (b + 0.5 * h * d)
        r = A.sum(1) / B.sum(1)
        dp = b + h * d
        g = r[:, None] * (2 * dp[0] - r[:, None] * dp[1])
        return r * A.sum(1), g

    def scan(freq):
        ang = 2 * np.pi * freq[:, None] * t
        X = np.stack([np.ones_like(ang), np.cos(ang), np.sin(ang)], axis=-1)
        M = np.linalg.pinv(X)
        pars = np.tile([-80.0, 0.0, 0.0], (len(freq), 1))
        v = np.einsum("ijk,ik->ij", X, pars)
        q, g = val(v)
        for i in range(20):
            step = np.einsum("ijk,ik->ij", M, g) * 115
            p = pars + np.clip(step, -6, 6)
            w = np.einsum("ijk,ik->ij", X, p)
            nq, ng = val(w)
            ok = (nq > q) & (np.hypot(p[:, 1], p[:, 2]) < 45) & (abs(p[:, 0] + 80) < 36)
            pars[ok] = p[ok]
            q[ok] = nq[ok]
            g[ok] = ng[ok]
            g[~ok] *= 0.4
        return q

    powergrid = np.concatenate([scan(chunk) for chunk in np.array_split(f, 35)])
    stat = powergrid - run(ab, P, phi)[0]
    ix = find_peaks(stat, distance=9)[0]
    print(
        "blind",
        [
            (round(float(1 / f[j]), 3), round(float(stat[j]), 2))
            for j in ix[np.argsort(-stat[ix])[:6]]
        ],
        "above",
        sum(stat[ix] > run(ab, P, phi)[-1]),
    )
    np.savetxt(
        "rvscan.csv", np.c_[1 / f, stat], delimiter=",", header="period,approx_delta"
    )


def bootrv():
    rng = np.random.default_rng(685)
    b = np.load("boot.npy")
    g = groups(t)
    u = np.unique(g)
    arr = []
    for row in b[:1500]:
        wt = rng.multinomial(len(u), np.ones(len(u)) / len(u))[g]
        arr.append(fitK(ab, wt, row[0], row[4]))
    np.save("bootrv", arr)
    print(
        "bootrv",
        np.percentile(arr, [2.5, 16, 50, 84, 97.5], axis=0),
        "negfrac",
        np.mean(np.array(arr)[:, 1] < 0),
    )
    print("drop", np.percentile([fitK(ab, g != j) for j in u], [0, 100], axis=0))


def fixedtests():
    ks = np.arange(-30, 30.1, 0.25)
    out = [ks]
    for label, zz, sel in [
        ("main", ab, 1),
        ("clean", ab, clean),
        ("Ca", calc("Ca", 11, "Ca"), 1),
        ("cool", calc("-0.75"), 1),
        ("hot", calc("hot", 11), 1),
        ("broad", calc("hot", 23), 1),
    ]:
        y = prof(zz, ks, sel)
        y -= y.min()
        out.append(y)
        print(
            label,
            fitK(zz, sel).round(2),
            "1sig",
            ks[y < 1][[0, -1]],
            "dchi -16,-13,0,13,16",
            np.interp([-16, -13, 0, 13, 16], ks, y).round(2),
        )
    np.savetxt(
        "kprofiles.csv",
        np.array(out).T,
        delimiter=",",
        header="K,main,clean,Ca,cool,hot,broad",
    )


def theory():
    b = np.load("boot.npy")
    aph = b[:, 1] / b[:, 5]
    kk = 2 * np.pi * aph * np.sin(np.radians(b[:, 2])) * 149597870.7 / (b[:, 0] * 86400)
    M = aph**3 / (b[:, 0] / 365.25) ** 2
    xx = np.random.default_rng(55).normal(1.41, 0.1, len(M))
    mm = np.array(
        [brentq(lambda y: y**3 / (x + y) ** 2 - f, 0.1, 2) for x, f in zip(xx, M)]
    )
    print("a, K, f, M", np.percentile([aph, kk, M, mm], [16, 50, 84], axis=1))


if __name__ == "__main__":
    theory()
    fixedtests()
    bootrv()
    blind(ab)
