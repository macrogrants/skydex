from astro import *


def evaluate(D, verbose=False):
    t, ang, pf, y, err = D[:, :5].T
    h = np.radians(ang)
    s, c = np.sin(h), np.cos(h)
    yr = (t - 2739.375) / 365.25
    X = np.c_[
        s,
        c,
        s * yr,
        c * yr,
        pf,
        np.sin(3 * h),
        np.cos(3 * h),
        np.sin(5 * h),
        np.cos(5 * h),
    ]
    groups = np.r_[0, np.cumsum(np.diff(t) > 0.30)]
    tau = (t - t0) / 61
    den = tau * tau + 1.535**2 + 2
    v = 1 - np.sqrt(1 - 4 / den**2)
    V = np.c_[s * v, c * v]
    M = np.c_[V, V * tau[:, None]]
    G = [
        np.c_[s * tau - sign * 1.535 * c, c * tau + sign * 1.535 * s] / den[:, None]
        for sign in [-1, 1]
    ]

    def fit(Z, keep):
        mat = np.c_[X, Z] / err[:, None]
        b = np.linalg.lstsq(mat[keep], (y / err)[keep], rcond=None)[0]
        r = y / err - mat @ b
        return r[keep] @ r[keep], r, b

    allgood = t > 0
    models = [[np.empty((len(t), 0))], [V], [M], G, [np.c_[M, g] for g in G]]
    best = [
        min([fit(z, allgood) for z in model], key=lambda val: val[0])
        for model in models
    ]
    c0, r0, b0 = best[0]
    cl, rl, bl = best[3]
    if verbose:
        cv = []
        for l, model in enumerate(models):
            rv = np.zeros_like(y)
            for a in np.unique(groups):
                mask = groups != a
                score, r, b = min([fit(z, mask) for z in model], key=lambda val: val[0])
                rv[~mask] = r[~mask]
            cv.append(rv @ rv)
        print("Held out sums null,static,moving,lens,joint", cv)
    return [
        (c0 - cl) / max(1, cl / (len(t) - 11)),
        np.linalg.norm(bl[-2:]),
        r0 * err,
        rl * err,
        bl,
    ]


if __name__ == "__main__":
    target = raw("strict")
    print("target", evaluate(target, True)[:2])
    data = rows("comparison")
    pool = []
    for src in sorted(set(x["source_id"] for x in data)):
        D = np.array(
            [
                [float(r[k]) for k in ("t", "angle", "pf", "al", "err")]
                for r in data
                if r["source_id"] == src
            ]
        )
        if len(D) < 30:
            continue
        stat, th, base, res, b = evaluate(D)
        pool.append((src, stat, th, D, base))
        print(src, len(D), stat, th)
    print(
        "control count,median,max",
        len(pool),
        np.median([r[1] for r in pool]),
        max(r[1] for r in pool),
    )

    def common(t):
        obs = []
        for src, stat, th, D, res in pool:
            j = abs(D[:, 0] - t).argmin()
            if abs(D[j, 0] - t) < 0.001:
                obs.append(res[j])
        return len(obs), np.median(obs) if obs else 0

    out = target.copy()
    for i, t in enumerate(target[:, 0]):
        n, offset = common(t)
        if n >= 6:
            out[i, 3] -= offset
        if abs(t - t0) < 214:
            print("event", t, n, offset)
    print("control median subtracted", evaluate(out, True)[:2])
    np.savetxt(
        root / "control_offsets.csv",
        np.c_[target[:, 0], target[:, 3] - out[:, 3]],
        delimiter=",",
        header="t,AL_median",
    )
